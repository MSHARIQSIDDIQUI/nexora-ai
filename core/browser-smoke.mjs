import { chromium } from 'playwright';
import assert from 'node:assert/strict';
const browser=await chromium.launch({headless:true});
try {
 for(const width of [390,768,1440]){
  const page=await browser.newPage({viewport:{width,height:900},acceptDownloads:true});
  const errors=[];page.on('pageerror',e=>errors.push(e.message));
  await page.goto('http://127.0.0.1:4173/');
  const studio=page.locator('#website-studio');
  await studio.getByLabel('Business',{exact:true}).fill('Synthetic boutique');
  await studio.getByLabel('Headline').fill('Elegant design');
  await studio.getByLabel('Description',{exact:true}).fill('Example business website');
  await studio.getByLabel('Contact',{exact:true}).fill('contact@example.com');
  await studio.getByLabel('Services (one per line: title | description)').fill('Design | Example service');
  await studio.getByLabel('Confirm design and content for generation').check();
  await studio.getByRole('button',{name:'Generate preview'}).click();
  const frame=page.frameLocator('iframe[title="Generated website preview"]');
  await frame.getByRole('heading',{name:'Elegant design'}).waitFor();
  await studio.getByLabel('Preview width').selectOption(width===390?'390px':width===768?'768px':'100%');
  const download=page.waitForEvent('download');
  await studio.getByRole('button',{name:'Export ZIP'}).click();
  assert.equal((await download).suggestedFilename(),'nexora-website.zip');
  assert.deepEqual(errors,[]);
  console.log('PASS editor preview and ZIP download at viewport',width);
  await studio.getByLabel('Extra pages (optional: slug | navigation label | title | body, one per line)').fill('about | About | About our boutique | Example company history\ncontact | Contact | Contact our boutique | Example contact details');
  await studio.getByLabel('Confirm design and content for generation').check();
  await studio.getByRole('button',{name:'Generate preview'}).click();
  await studio.getByLabel('Preview page').selectOption('about.html');
  await frame.getByRole('heading',{name:'About our boutique',exact:true,level:1}).waitFor();
  await studio.getByLabel('Preview page').selectOption('contact.html');
  await frame.getByRole('heading',{name:'Contact our boutique',exact:true,level:1}).waitFor();
  const multiDownload=page.waitForEvent('download');
  await studio.getByRole('button',{name:'Export ZIP'}).click();
  assert.equal((await multiDownload).suggestedFilename(),'nexora-website.zip');
  assert.deepEqual(errors,[]);
  console.log('PASS multi-page preview and ZIP download at viewport',width);
  await page.close();
 }
}finally{await browser.close()}

export const STORE="nexora-commerce-workspace-v2";
export const currencies=["USD","GBP","EUR","PKR","AED","CAD","AUD","SAR"] as const;
export type Item={sku:string;name:string;category:string;label:string;price:string;stock:number};
export type Options={currency:string;discount_type:"percent"|"fixed";discount:string;tax_rate:string;tax_mode:"exclusive"|"inclusive";shipping:string;shipping_taxable:boolean};
export type Order={id:string;created:string;lines:{sku:string;name:string;label:string;quantity:number;unit_price:string}[];options:Options;quote:Record<string,string>;outcome:"success"|"failure"|"cancelled";payment_status:"not_processed";state:"confirmed"|"failed"|"cancelled"|"voided"};
export type Store={items:Item[];cart:Record<string,number>;options:Options;promotion:{code:string;type:"percent"|"fixed";value:string};orders:Order[]};
export const defaults:Options={currency:"USD",discount_type:"percent",discount:"0",tax_rate:"0",tax_mode:"exclusive",shipping:"0",shipping_taxable:false};
export function validateItem(i:Item):Item{
 if(!/^[A-Za-z0-9][A-Za-z0-9._-]{0,79}$/.test(i.sku)||!i.name.trim()||i.name.length>200||!i.category.trim()||i.category.length>100||!i.label.trim()||i.label.length>200||!/^\d{1,6}(\.\d{1,2})?$/.test(i.price)||!Number.isInteger(i.stock)||i.stock<0||i.stock>1000000)throw Error("Check SKU, product details, nonnegative price and whole stock quantity");
 return {...i,name:i.name.trim(),category:i.category.trim(),label:i.label.trim()};
}
export function initial():Store{return {items:[],cart:{},options:{...defaults},promotion:{code:"DEMO10",type:"percent",value:"10"},orders:[]}}
export function validateOptions(o:Options){
 if(!currencies.some(c=>c===o.currency)||!["percent","fixed"].includes(o.discount_type)||!["exclusive","inclusive"].includes(o.tax_mode)||typeof o.shipping_taxable!=="boolean"||![o.discount,o.tax_rate,o.shipping].every(v=>typeof v==="string"&&/^\d{1,6}(\.\d{1,2})?$/.test(v))||Number(o.tax_rate)>100||(o.discount_type==="percent"&&Number(o.discount)>100))throw Error("Invalid discount, tax, currency or shipping");
 return o;
}
export function setItem(s:Store,item:Item,previous?:string):Store{
 const v=validateItem(item);if(previous&&previous!==v.sku)throw Error("Existing SKU cannot be renamed");
 if(s.items.some(i=>i.sku.toLowerCase()===v.sku.toLowerCase()&&i.sku!==previous))throw Error("Duplicate SKU");
 if(!previous&&s.items.length>=100)throw Error("Maximum 100 SKU records");
 const items=previous?s.items.map(i=>i.sku===previous?v:i):[...s.items,v];
 const cart={...s.cart,[v.sku]:Math.min(s.cart[v.sku]||0,v.stock)};
 return {...s,items,cart};
}
export function removeItem(s:Store,sku:string):Store{
 if(s.orders.some(o=>o.state==="confirmed"&&o.lines.some(l=>l.sku===sku)))throw Error("Void confirmed simulated orders before removing this SKU");
 const cart={...s.cart};delete cart[sku];return {...s,items:s.items.filter(i=>i.sku!==sku),cart};
}
export function setQuantity(s:Store,sku:string,n:number):Store{
 const i=s.items.find(i=>i.sku===sku);if(!i||!Number.isInteger(n)||n<0||n>Math.min(i.stock,10000))throw Error("Quantity exceeds available stock or line limit");
 return {...s,cart:{...s.cart,[sku]:n}};
}
export function quoteRequest(s:Store){
 const options=validateOptions(s.options);
 const selections=s.items.filter(i=>(s.cart[i.sku]||0)>0).map(i=>({sku:i.sku,quantity:s.cart[i.sku]}));
 if(!selections.length)throw Error("Cart is empty");
 return {catalogue:{products:s.items.map(i=>({name:i.name,category:i.category,variants:[{sku:i.sku,label:i.label,price:i.price,stock:i.stock}]}))},selections,options:{...options,lines:[{sku:"placeholder",quantity:1,unit_price:0}]}};
}
export function fingerprint(s:Store){return JSON.stringify(quoteRequest(s))}
export function place(s:Store,quotedKey:string,quote:Record<string,string>,outcome:Order["outcome"]):Store{
 if(fingerprint(s)!==quotedKey||quote.currency!==s.options.currency||quote.payment_status!=="not_processed"||!/^\d+\.\d{2}$/.test(quote.total))throw Error("Quote is stale or invalid; recalculate");
 if(s.orders.length>=100)throw Error("Export the workspace and start a separate simulation before recording more orders");
 const lines=s.items.filter(i=>(s.cart[i.sku]||0)>0).map(i=>({sku:i.sku,name:i.name,label:i.label,quantity:s.cart[i.sku],unit_price:i.price}));
 for(const l of lines)if(l.quantity>Math.min(s.items.find(i=>i.sku===l.sku)!.stock,10000))throw Error("Insufficient stock");
 const order:Order={id:crypto.randomUUID(),created:new Date().toISOString(),lines,options:{...s.options},quote:{...quote},outcome,payment_status:"not_processed",state:outcome==="success"?"confirmed":outcome==="failure"?"failed":"cancelled"};
 return {...s,orders:[order,...s.orders],items:outcome==="success"?s.items.map(i=>({...i,stock:i.stock-(s.cart[i.sku]||0)})):s.items,cart:outcome==="success"?{}:s.cart};
}
export function voidOrder(s:Store,id:string):Store{
 const o=s.orders.find(x=>x.id===id);if(!o||o.state!=="confirmed")throw Error("Only confirmed simulations can be voided once");
 const items=s.items.map(i=>({...i,stock:i.stock+(o.lines.find(l=>l.sku===i.sku)?.quantity||0)}));if(items.some(i=>i.stock>1000000)||o.lines.some(l=>!items.some(i=>i.sku===l.sku)))throw Error("Stock restoration outside catalogue limits");
 return {...s,items,orders:s.orders.map(x=>x.id===id?{...x,state:"voided"}:x)};
}
export function applyPromotion(s:Store,code:string):Store{
 if(!s.promotion.code||code.trim().toUpperCase()!==s.promotion.code)throw Error("Unknown promotion code");
 return {...s,options:validateOptions({...s.options,discount_type:s.promotion.type,discount:s.promotion.value})};
}
export function setPromotion(s:Store,code:string,type:Options["discount_type"],value:string):Store{
 code=code.trim().toUpperCase();if(!/^[A-Z0-9_-]{1,30}$/.test(code))throw Error("Use a 1–30 character promotion code");
 validateOptions({...s.options,discount_type:type,discount:value});return {...s,promotion:{code,type,value}};
}

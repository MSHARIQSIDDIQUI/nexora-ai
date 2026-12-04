// Only a fixed studio identity is carried in navigation; no client data or observed state.
export const studioScopes={
"application-registry":["Application registry","Review the recorded roadmap and evidence; planned capabilities are not available engines."],
"project-workspace":["Legacy project workspace","Separate legacy records; export authorized records and manually attach them to a professional project."],
"shared-brief":["Shared brief","Legacy brief records remain separate; review the current professional brief."],
"chatgpt-execution":["ChatGPT Execution","Manual capability assessment, no automatic AI execution."],
"orchestrator":["Guided workflow","Review the task stages and identify blockers; legacy records are separate."],
"execution-engine":["Execution engine","Supported generators only; unknown job schemas and unsupported features require external help."],
"local-ai":["Local AI","Optional user-configured local model; no installation or runtime guarantee."],
"cloud-ai":["Cloud AI","Optional providers may incur fees; no new expenditure or automatic requests."],
"custom-project":["Custom software","Review source bundles and static checks; no arbitrary hosted runtime."],
"acceptance-tests":["Acceptance testing","Record observed evidence; proposed checks do not establish a test pass."],
"delivery-workspace":["Delivery workspace","Review real artifacts and evidence before delivery; no automatic client contact."],
"capability-manager":["Capability gap manager","Assess missing requirements and dependencies; no fictional verification."],
"skill-manager":["Skill manager","Review licenses, dependencies and evidence; no automatic installation."],
"market-benchmark":["Freelance benchmark","Evaluate genuine briefs and feasibility; no bidding or outreach."],
"projects":["Legacy project records","Project records are separate from the professional workspace."],
"project-knowledge":["Project knowledge","Reusable lessons require fresh verification."],
"planner":["Project planning","Adapt the plan to actual requirements and engine scope."],
"website-studio":["Website Studio","Static HTML/CSS export and design review; backend and live forms require external work."],
"ai-website":["AI website development","Manual AI-generated website code; review before preview or execution."],
"design-tools":["Design tools","Design research and static review; not a full image or video generator."],
"reporting-studio":["Reporting Studio","Compatible sales CSV files to XLSX; verify totals and precision independently."],
"automation-studio":["Automation Studio","Inactive n8n workflow JSON, structural checks only; actual runtime and credentials are external."],
"commerce-studio":["Commerce Studio","Local simulated checkout, tax and promotions; no real payments or storefront."],
"crm-studio":["CRM Studio","Local demo and opportunity management; no automated outreach."],
"seo-studio":["SEO Studio","Single-page HTML audit, not live rankings or a complete crawl."],
"legacy":["Existing tools overview","Select a specific task and explain the desired deliverable."],
"business-discovery":["Business discovery","Public-source location/business lookup; verify coverage, provenance and website status."],
"uk-food-discovery":["UK food business discovery","FSA data and snapshots; distinguish live retrieval from offline records."],
"market-trends":["Market and audience trends","Authorized aggregate data and public search interest; no live demographic inference."],
"legacy-invoice":["Invoice tracker","Legacy CSV processing; verify totals and source completeness."],
"legacy-sales":["Sales analytics","Legacy CSV analysis; verify inputs, calculations and output."],
"legacy-tools":["Legacy invoice and sales tools","Identify the specific CSV tool and verify the result."]
} as const;
export type StudioId=keyof typeof studioScopes;
export function studioId(value:string):StudioId|undefined{return Object.prototype.hasOwnProperty.call(studioScopes,value)?value as StudioId:undefined}
export function studioFromHash(hash:string){return hash.startsWith("#navigator/")?studioId(hash.slice(11)):undefined}
export function studioHref(id:StudioId){return "/#navigator/"+id}
export function studioContext(id:StudioId,goal:string){
 if(!goal.trim()||goal.length>3000)throw Error("Describe the task or problem in up to 3,000 characters.");
 const [name,scope]=studioScopes[id];
 return JSON.stringify({studio:name,scope,operatorReportedGoal:goal.trim(),limits:"Only the studio identity and operator description were transferred. No actual file, screen contents, error log, test result, legacy record or approval was imported. Ask for missing authorized inputs and distinguish proposed actions from verified results."},null,2);
}

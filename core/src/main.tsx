import React,{useState} from "react";
import {createRoot} from "react-dom/client";
import "./style.css";
import Projects from "./Projects";
import Orchestrator from "./Orchestrator";
import LocalAI from "./LocalAI";
import AcceptanceTests from "./AcceptanceTests";
import CapabilityManager from "./CapabilityManager";
import CustomProject from "./CustomProject";
import ExecutionEngine from "./ExecutionEngine";
import Planner from "./Planner";
import WebsiteStudio from "./WebsiteStudio";
import AIWebsite from "./AIWebsite";
import DesignTools from "./DesignTools";
const palettes=["Midnight Violet","Emerald Night","Sapphire Night","Black and Gold","Soft Ivory"] as const;
type Palette=typeof palettes[number];
type Module={name:string;description:string;url?:string};
const modules:Module[]=[
{name:"Capability Gap Manager",description:"Track unmet requirements and prioritize evidence-based expansion",url:"#capability-manager"},
{name:"Custom Project Execution",description:"Prepare and inspect AI-generated source bundles",url:"#custom-project"},
{name:"Lead Intelligence",description:"Discover businesses and manage leads",url:"https://mshariqsiddiqui.github.io/Nexora-new/"},
{name:"Market Intelligence",description:"Separate market trends workspace",url:"https://mshariqsiddiqui.github.io/Nexora-new/trends/"},
{name:"Invoice Tracker",description:"Process invoice CSV files",url:"./legacy-tools.html?tool=invoice#tools"},
{name:"Sales Analytics",description:"Analyse sales CSV files",url:"./legacy-tools.html?tool=sales#tools"},
{name:"Website Studio",description:"Local website editor and design tools",url:"#website-studio"},
{name:"AI Project Manager",description:"Analyze client briefs and prepare approved implementation prompts",url:"#execution-engine"},
...["Excel Studio","Document Studio","Automation Studio","Creative Studio","Accounting Studio","Freelancer Studio"].map(name=>({name,description:"Planned — subject to benchmark validation"}))];
function App(){const [palette,setPalette]=useState<Palette>(()=>{try{const p=localStorage.getItem("nexora-core-palette");return palettes.find(x=>x===p)??palettes[0]}catch{return palettes[0]}});const [query,setQuery]=useState("");return <main data-palette={palette}><header><div><small>NEXORA / CORE v0.26.1</small><h1>Nexora AI</h1><p>Less busywork. More possibility.</p></div><label>Palette<select value={palette} onChange={e=>{const p=e.target.value as Palette;setPalette(p);try{localStorage.setItem("nexora-core-palette",p)}catch{}}}>{palettes.map(p=><option key={p}>{p}</option>)}</select></label></header><section><h2>Your workspace</h2><p>Existing tools open in their original workspaces. Planned modules are not yet available.</p><label>Find a module<input value={query} onChange={e=>setQuery(e.target.value)} placeholder="Search modules"/></label><div className="grid">{modules.filter(m=>(m.name+" "+m.description).toLowerCase().includes(query.toLowerCase())).map(m=><article key={m.name}><small>{m.url?"EXISTING WORKSPACE":"PLANNED"}</small><h3>{m.name}</h3><p>{m.description}</p>{m.url?<a href={m.url} target={m.url.startsWith("#")?"_self":"_blank"} rel="noopener noreferrer">Open workspace ↗</a>:<span>Not implemented</span>}</article>)}</div>{!modules.some(m=>(m.name+" "+m.description).toLowerCase().includes(query.toLowerCase()))&&<p>No matching modules.</p>}</section><Orchestrator/><ExecutionEngine/><LocalAI/><CustomProject/><AcceptanceTests/><CapabilityManager/><Projects/><Planner/><section><h2>Website development workspace</h2><nav aria-label="Website tools"><a href="#website-studio">Editor</a> · <a href="#ai-website">AI development</a> · <a href="#design-tools">Design research and QA</a></nav></section><WebsiteStudio/><AIWebsite/><DesignTools/><footer>Development preview · No paid services or AI API calls</footer></main>}
createRoot(document.getElementById("root")!).render(<App/>);
import {lazy,Suspense,useState,useEffect,Component,type ReactNode} from "react";
import {createRoot} from "react-dom/client";
import Professional from "./Professional";
import {studioFromHash} from "./studioNavigator";
import "./style.css";
const Legacy=lazy(()=>import("./LegacyWorkspace"));
class LoadBoundary extends Component<{children:ReactNode},{failed:boolean}>{
 state={failed:false};
 static getDerivedStateFromError(){return {failed:true}}
 render(){return this.state.failed?<main><h1>Workspace could not load</h1><p>Saved project data has not been changed.</p><a href="#professional" onClick={()=>{location.hash="#professional";location.reload()}}>Return to project workspace</a></main>:this.props.children}
}
function WorkspaceRoot(){
 const [hash,H]=useState(()=>location.hash);
 useEffect(()=>{const changed=()=>H(location.hash);window.addEventListener("hashchange",changed);return()=>window.removeEventListener("hashchange",changed)},[]);
 return !hash||hash==="#overview"||hash==="#professional"||!!studioFromHash(hash)?<Professional key={studioFromHash(hash)??"professional"}/>:<LoadBoundary><Suspense fallback={<main aria-busy="true"><p>Loading existing tools…</p></main>}><Legacy/></Suspense></LoadBoundary>
}
createRoot(document.getElementById("root")!).render(<WorkspaceRoot/>);

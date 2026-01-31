import mermaid from "mermaid";
import { Canvg } from "canvg";
mermaid.initialize({ startOnLoad: false });
export async function renderMermaidToSvg(code){ const id="m_"+Math.random().toString(16).slice(2); return (await mermaid.render(id, code)).svg; }
export async function svgToPngBlob(svg, width=1600, height=900){
  const canvas=document.createElement("canvas"); canvas.width=width; canvas.height=height;
  const ctx=canvas.getContext("2d"); const v=await Canvg.fromString(ctx, svg); await v.render();
  return await new Promise((resolve)=>canvas.toBlob(resolve,"image/png"));
}

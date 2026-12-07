#!/usr/bin/env python3
from pathlib import Path
import json

ROOT = Path.home() / "quadrante-frontend"
if not ROOT.exists():
    raise SystemExit(f"Pasta não encontrada: {ROOT}")

FILES = {
'src/main.jsx': '''import React from "react";
import ReactDOM from "react-dom/client";
import { BrowserRouter } from "react-router-dom";
import App from "./App";
import "./styles.css";
ReactDOM.createRoot(document.getElementById("root")).render(<React.StrictMode><BrowserRouter><App /></BrowserRouter></React.StrictMode>);
''',
'src/App.jsx': '''import { Navigate, Route, Routes } from "react-router-dom";
import Publico from "./pages/Publico";
import Login from "./pages/Login";
import AdminLayout from "./components/AdminLayout";
import Dashboard from "./pages/admin/Dashboard";
import Encontros from "./pages/admin/Encontros";
import Equipes from "./pages/admin/Equipes";
import Participantes from "./pages/admin/Participantes";
import Coordenadores from "./pages/admin/Coordenadores";
import Relatorios from "./pages/admin/Relatorios";
function Protegida({children}) { return sessionStorage.getItem("quadrante_admin")==="true" ? children : <Navigate to="/admin/login" replace/>; }
export default function App(){return <Routes>
<Route path="/" element={<Publico/>}/><Route path="/admin/login" element={<Login/>}/>
<Route path="/admin" element={<Protegida><AdminLayout/></Protegida>}>
<Route index element={<Dashboard/>}/><Route path="encontros" element={<Encontros/>}/><Route path="equipes" element={<Equipes/>}/>
<Route path="participantes" element={<Participantes/>}/><Route path="coordenadores" element={<Coordenadores/>}/><Route path="relatorios" element={<Relatorios/>}/>
</Route><Route path="*" element={<Navigate to="/" replace/>}/></Routes>}
''',
'src/services/api.js': '''import axios from "axios";
const api = axios.create({baseURL: import.meta.env.VITE_API_URL || "http://localhost:8000",headers:{"Content-Type":"application/json"}});
export default api;
''',
'src/pages/Login.jsx': '''import {useState} from "react"; import {useNavigate} from "react-router-dom";
export default function Login(){const [usuario,setUsuario]=useState("admin"),[senha,setSenha]=useState(""),[erro,setErro]=useState("");const nav=useNavigate();
function entrar(e){e.preventDefault();if(usuario==="admin"&&senha==="Quadrante@2027"){sessionStorage.setItem("quadrante_admin","true");nav("/admin");}else setErro("Usuário ou senha incorretos.");}
return <main className="login-wrap"><form className="login-card" onSubmit={entrar}><div className="brand-mark">Q</div><p className="eyebrow">ÁREA RESTRITA</p><h1>Painel Quadrante</h1><p className="muted">Acesse a administração do encontro.</p>
<label>Usuário<input value={usuario} onChange={e=>setUsuario(e.target.value)} autoComplete="username"/></label><label>Senha<input type="password" value={senha} onChange={e=>setSenha(e.target.value)} autoComplete="current-password"/></label>
{erro&&<p className="error">{erro}</p>}<button className="primary full">Entrar</button><a className="back-link" href="/">Voltar à inscrição</a><small className="warning">Senha provisória de desenvolvimento; não oferece proteção real.</small></form></main>}
''',
'src/components/AdminLayout.jsx': '''import {NavLink,Outlet,useNavigate} from "react-router-dom";
const links=[["","Visão geral"],["encontros","Encontros"],["equipes","Equipes"],["participantes","Participantes"],["coordenadores","Coordenadores"],["relatorios","Relatórios"]];
export default function AdminLayout(){const nav=useNavigate();function sair(){sessionStorage.removeItem("quadrante_admin");nav("/admin/login");}
return <div className="admin-shell"><aside className="sidebar"><div className="side-brand"><span className="brand-mark small">Q</span><div><b>QUADRANTE</b><small>Administração</small></div></div><nav>{links.map(([to,label])=><NavLink end={to===""} key={to} to={"/admin"+(to?"/"+to:"")}>{label}</NavLink>)}</nav><button className="logout" onClick={sair}>Sair do painel</button></aside><main className="admin-main"><header className="topbar"><span>Painel administrativo</span><span className="admin-pill">Administrador</span></header><section className="page-content"><Outlet/></section></main></div>}}
''',
'src/components/ApiState.jsx': '''export function Loading(){return <p className="muted">Carregando...</p>} export function ApiError({message}){return <p className="error">{message||"Falha ao consultar a API."}</p>} export function Empty(){return <p className="empty">Nenhum registro encontrado.</p>}
''',
'src/pages/admin/Dashboard.jsx': '''import {useEffect,useState} from "react";import api from "../../services/api";import {Loading,ApiError} from "../../components/ApiState";
export default function Dashboard(){const [d,setD]=useState(null),[err,setErr]=useState("");useEffect(()=>{Promise.all([api.get("/encontros"),api.get("/pessoas"),api.get("/inscricoes/")]).then(([e,p,i])=>setD({e:e.data,p:p.data,i:i.data})).catch(()=>setErr("Falha ao consultar API. Confira o FastAPI e o CORS."));},[]);
return <><div className="page-heading"><div><p className="eyebrow">RESUMO</p><h1>Visão geral</h1><p className="muted">Acompanhe os dados do Quadrante.</p></div></div>{err&&<ApiError message={err}/ >}{!d&&!err&&<Loading/>}{d&&<div className="stats-grid"><article className="stat-card"><span>Encontros</span><strong>{d.e.length}</strong></article><article className="stat-card"><span>Pessoas cadastradas</span><strong>{d.p.length}</strong></article><article className="stat-card"><span>Inscrições</span><strong>{d.i.length}</strong></article></div>}<div className="notice"><b>Resumo do sistema</b><p>Os indicadores são consultados diretamente na API.</p></div></>}}
''',
'src/pages/admin/Encontros.jsx': '''import {useEffect,useState} from "react";import api from "../../services/api";import {ApiError,Empty} from "../../components/ApiState";
export default function Encontros(){const [items,setItems]=useState([]),[nome,setNome]=useState(""),[ed,setEd]=useState(""),[ano,setAno]=useState(new Date().getFullYear()),[msg,setMsg]=useState(""),[err,setErr]=useState("");
async function load(){try{setItems((await api.get("/encontros")).data);setErr("");}catch{setErr("Não foi possível carregar os encontros.");}}useEffect(()=>{load();},[]);
async function criar(e){e.preventDefault();try{await api.post("/encontros",{nome,numero_edicao:Number(ed),ano:Number(ano)});setNome("");setEd("");setMsg("Encontro criado.");load();}catch(x){setMsg(x.response?.data?.detail||"Erro ao criar.");}}
return <><div className="page-heading"><div><p className="eyebrow">CONFIGURAÇÃO</p><h1>Encontros</h1><p className="muted">Cadastre e consulte as edições.</p></div></div><form className="panel form-grid" onSubmit={criar}><h2>Novo encontro</h2><label className="span-all">Nome<input required value={nome} onChange={e=>setNome(e.target.value)} placeholder="XXXV ECPM"/></label><label>Edição<input type="number" min="1" required value={ed} onChange={e=>setEd(e.target.value)}/></label><label>Ano<input type="number" min="2001" required value={ano} onChange={e=>setAno(e.target.value)}/></label><button className="primary">Criar encontro</button>{msg&&<p className="muted span-all">{msg}</p>}</form>{err&&<ApiError message={err}/>}<div className="panel"><h2>Encontros cadastrados</h2>{!items.length?<Empty/>:<div className="table-wrap"><table><thead><tr><th>Encontro</th><th>Edição</th><th>Ano</th><th>Inscrições</th></tr></thead><tbody>{items.map(x=><tr key={x.id}><td>{x.nome}</td><td>{x.numero_edicao}</td><td>{x.ano}</td><td>{x.inscricoes_abertas?"Abertas":"Fechadas"}</td></tr>)}</tbody></table></div>}</div></>}}
''',
'src/pages/admin/Equipes.jsx': '''import {useEffect,useState} from "react";import api from "../../services/api";import {ApiError,Empty} from "../../components/ApiState";
export default function Equipes(){const [items,setItems]=useState([]),[nome,setNome]=useState(""),[msg,setMsg]=useState(""),[err,setErr]=useState("");async function load(){try{setItems((await api.get("/equipes")).data);setErr("");}catch{setErr("Falha ao carregar equipes.");}}useEffect(()=>{load();},[]);
async function criar(e){e.preventDefault();try{await api.post("/equipes",{nome});setNome("");setMsg("Equipe cadastrada.");load();}catch(x){setMsg(x.response?.data?.detail||"Erro ao cadastrar.");}}
async function toggle(x){try{await api.patch(`/equipes/${x.id}`,{ativo:!x.ativo});load();}catch{setMsg("Falha ao atualizar.");}}
return <><div className="page-heading"><div><p className="eyebrow">ORGANIZAÇÃO</p><h1>Equipes</h1><p className="muted">Cadastro geral de equipes.</p></div></div><form className="panel inline-form" onSubmit={criar}><label>Nome da equipe<input required value={nome} onChange={e=>setNome(e.target.value)}/></label><button className="primary">Adicionar</button></form>{msg&&<p className="muted">{msg}</p>}{err&&<ApiError message={err}/>}<div className="panel"><h2>Equipes</h2>{!items.length?<Empty/>:<div className="table-wrap"><table><thead><tr><th>Nome</th><th>Situação</th><th>Ação</th></tr></thead><tbody>{items.map(x=><tr key={x.id}><td>{x.nome}</td><td>{x.ativo?"Ativa":"Inativa"}</td><td><button className="secondary small-btn" onClick={()=>toggle(x)}>{x.ativo?"Desativar":"Ativar"}</button></td></tr>)}</tbody></table></div>}</div></>}}
''',
'src/pages/admin/Participantes.jsx': '''import {useEffect,useState} from "react";import api from "../../services/api";import {ApiError,Empty} from "../../components/ApiState";
export default function Participantes(){const [ev,setEv]=useState([]),[id,setId]=useState(""),[rows,setRows]=useState([]),[people,setPeople]=useState({}),[err,setErr]=useState("");
useEffect(()=>{api.get("/encontros").then(r=>{setEv(r.data);if(r.data[0])setId(String(r.data[0].id));}).catch(()=>setErr("Falha ao carregar encontros."));},[]);
useEffect(()=>{if(!id)return;Promise.all([api.get(`/inscricoes/?encontro_id=${id}`),api.get("/pessoas")]).then(([i,p])=>{setRows(i.data);setPeople(Object.fromEntries(p.data.map(x=>[x.id,x])));}).catch(()=>setErr("Falha ao carregar participantes."));},[id]);
return <><div className="page-heading"><div><p className="eyebrow">INSCRIÇÕES</p><h1>Participantes</h1><p className="muted">Consulte inscritos por edição.</p></div></div><div className="panel"><label>Encontro<select value={id} onChange={e=>setId(e.target.value)}>{ev.map(x=><option key={x.id} value={x.id}>{x.nome} — {x.ano}</option>)}</select></label></div>{err&&<ApiError message={err}/>}<div className="panel"><h2>Inscrições ({rows.length})</h2>{!rows.length?<Empty/>:<div className="table-wrap"><table><thead><tr><th>Participante</th><th>Tipo</th><th>Equipe escolhida</th></tr></thead><tbody>{rows.map(x=><tr key={x.id}><td>{x.tipo_participacao==="Individual"?(people[x.pessoa_id]?.nome_completo||"Pessoa "+x.pessoa_id):"Casal — vínculo "+x.vinculo_conjugal_id}</td><td>{x.tipo_participacao}</td><td>Equipe #{x.equipe_encontro_id}</td></tr>)}</tbody></table></div>}</div></>}}
''',
'src/pages/admin/Coordenadores.jsx': '''import {useEffect,useState} from "react";import api from "../../services/api";import {ApiError,Empty} from "../../components/ApiState";
export default function Coordenadores(){const [events,setEvents]=useState([]),[event,setEvent]=useState(""),[teams,setTeams]=useState([]),[list,setList]=useState([]),[people,setPeople]=useState([]),[couples,setCouples]=useState([]),[team,setTeam]=useState(""),[kind,setKind]=useState("pessoa"),[person,setPerson]=useState(""),[couple,setCouple]=useState(""),[msg,setMsg]=useState(""),[err,setErr]=useState("");
useEffect(()=>{Promise.all([api.get("/encontros"),api.get("/pessoas"),api.get("/vinculos-conjugais")]).then(([e,p,c])=>{setEvents(e.data);setPeople(p.data);setCouples(c.data.filter(x=>x.ativo));if(e.data[0])setEvent(String(e.data[0].id));}).catch(()=>setErr("Falha ao carregar dados."));},[]);
async function load(){if(!event)return;try{const t=(await api.get(`/equipes-encontros/?encontro_id=${event}`)).data;setTeams(t);const all=(await api.get("/coordenacoes-equipes/")).data;setList(all.filter(x=>t.some(y=>y.id===x.equipe_encontro_id)));}catch{setErr("Falha ao carregar equipes/coordenações.");}}useEffect(()=>{load();},[event]);
async function save(e){e.preventDefault();try{await api.post("/coordenacoes-equipes/",{equipe_encontro_id:Number(team),pessoa_id:kind==="pessoa"?Number(person):null,vinculo_conjugal_id:kind==="casal"?Number(couple):null});setMsg("Coordenador atribuído.");load();}catch(x){setMsg(x.response?.data?.detail||"Não foi possível atribuir. A equipe pode já ter coordenador.");}}
return <><div className="page-heading"><div><p className="eyebrow">LIDERANÇA</p><h1>Coordenadores</h1><p className="muted">Atribua um responsável por equipe.</p></div></div><div className="panel"><label>Encontro<select value={event} onChange={e=>setEvent(e.target.value)}>{events.map(x=><option key={x.id} value={x.id}>{x.nome} — {x.ano}</option>)}</select></label></div><form className="panel form-grid" onSubmit={save}><h2>Nova coordenação</h2><label className="span-all">Equipe<select required value={team} onChange={e=>setTeam(e.target.value)}><option value="">Selecione</option>{teams.map(x=><option key={x.id} value={x.id}>{x.nome_no_encontro}</option>)}</select></label><label>Tipo<select value={kind} onChange={e=>setKind(e.target.value)}><option value="pessoa">Pessoa</option><option value="casal">Casal</option></select></label>{kind==="pessoa"?<label>Pessoa<select required value={person} onChange={e=>setPerson(e.target.value)}><option value="">Selecione</option>{people.map(x=><option key={x.id} value={x.id}>{x.nome_completo}</option>)}</select></label>:<label>Casal<select required value={couple} onChange={e=>setCouple(e.target.value)}><option value="">Selecione</option>{couples.map(x=><option key={x.id} value={x.id}>{x.nome_feminino} e {x.nome_masculino}</option>)}</select></label>}<button className="primary">Salvar coordenador</button>{msg&&<p className="muted span-all">{msg}</p>}</form>{err&&<ApiError message={err}/>}<div className="panel"><h2>Coordenações</h2>{!list.length?<Empty/>:<div className="table-wrap"><table><thead><tr><th>Equipe</th><th>Responsável</th></tr></thead><tbody>{list.map(x=><tr key={x.id}><td>{teams.find(t=>t.id===x.equipe_encontro_id)?.nome_no_encontro||"Equipe "+x.equipe_encontro_id}</td><td>{x.pessoa_id?(people.find(p=>p.id===x.pessoa_id)?.nome_completo||"Pessoa "+x.pessoa_id):"Casal — vínculo "+x.vinculo_conjugal_id}</td></tr>)}</tbody></table></div>}</div></>}}
''',
'src/pages/admin/Relatorios.jsx': '''export default function Relatorios(){return <><div className="page-heading"><div><p className="eyebrow">DOCUMENTOS</p><h1>Relatórios</h1><p className="muted">Relatórios e PDFs separados por equipe.</p></div></div><div className="panel"><h2>PDFs por equipe</h2><p className="muted">A tela está preparada. A geração será conectada quando criarmos o endpoint de relatórios no backend.</p><span className="status off">Aguardando endpoint</span></div></>}}
''',
'src/styles.css': '''@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');
:root{font-family:"DM Sans",sans-serif;color:#26332d;background:#f5f7f4}*{box-sizing:border-box}body{margin:0;min-width:320px}button,input,select{font:inherit}button{cursor:pointer;border:0}.primary{background:#526b55;color:white;padding:12px 18px;border-radius:10px;font-weight:700}.secondary{background:#edf2ec;color:#405843;padding:8px 12px;border-radius:8px}.full{width:100%;margin-top:8px}.muted{color:#77827b;line-height:1.55}.eyebrow{font-size:11px;letter-spacing:1.7px;font-weight:700;color:#71836e}.error{color:#a33d36;background:#fff0ee;padding:10px;border-radius:8px}.empty{color:#7b867f;padding:14px 0}.login-wrap{min-height:100vh;display:grid;place-items:center;padding:24px;background:#edf2eb}.login-card{width:min(100%,410px);background:white;border:1px solid #e6ebe5;border-radius:22px;padding:34px;box-shadow:0 18px 60px #26332d12}.brand-mark{width:48px;height:48px;border-radius:15px;background:#526b55;color:white;display:grid;place-items:center;font:800 25px Manrope;margin-bottom:22px}.brand-mark.small{width:36px;height:36px;font-size:18px;margin:0}.login-card h1,.page-heading h1{font:800 30px Manrope;margin:4px 0}.login-card label,.panel label{display:grid;gap:7px;font-size:13px;font-weight:600;margin:16px 0}.login-card input,.panel input,.panel select{width:100%;padding:11px 12px;border:1px solid #dce3dc;border-radius:9px;background:#fff}.warning{display:block;color:#9a8052;font-size:11px;line-height:1.5;text-align:center}.back-link{display:block;text-align:center;margin:18px;color:#526b55;text-decoration:none;font-size:13px}.admin-shell{min-height:100vh;display:flex}.sidebar{width:245px;background:#263b2e;color:#eaf0e9;padding:25px 16px;display:flex;flex-direction:column;flex-shrink:0}.side-brand{display:flex;align-items:center;gap:11px;padding:0 8px 30px}.side-brand b{font:800 15px Manrope;letter-spacing:1px}.side-brand small{display:block;color:#b8c7b8;font-size:11px;margin-top:3px}.sidebar nav{display:grid;gap:6px}.sidebar nav a{color:#d4dfd4;text-decoration:none;padding:11px 13px;border-radius:9px;font-size:14px}.sidebar nav a.active,.sidebar nav a:hover{background:#405a46;color:white}.logout{margin-top:auto;background:#354b3a;color:#eaf0e9;padding:12px;border-radius:9px}.admin-main{flex:1;min-width:0}.topbar{height:68px;background:white;border-bottom:1px solid #e8ece7;display:flex;align-items:center;justify-content:space-between;padding:0 32px;color:#59665e;font-size:13px}.admin-pill{background:#edf3eb;color:#526b55;padding:7px 11px;border-radius:20px}.page-content{max-width:1180px;margin:auto;padding:34px}.page-heading{margin-bottom:25px}.page-heading h1{font-size:29px}.panel,.stat-card{background:white;border:1px solid #e7ece6;border-radius:15px;padding:22px;margin-bottom:20px}.panel h2{font:700 17px Manrope;margin:0 0 17px}.stats-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px;margin-bottom:20px}.stat-card span{display:block;color:#7a857d;font-size:13px}.stat-card strong{display:block;font:800 32px Manrope;margin-top:10px;color:#405843}.notice{background:#edf3eb;border-radius:12px;padding:18px;color:#4c604f}.notice p{margin-bottom:0;font-size:13px}.form-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:0 16px}.form-grid h2,.span-all{grid-column:1/-1}.form-grid .primary{justify-self:start;margin-top:10px}.inline-form{display:flex;align-items:end;gap:15px}.inline-form label{flex:1;margin:0}.table-wrap{overflow-x:auto}table{border-collapse:collapse;width:100%;font-size:13px;text-align:left}th,td{padding:13px 11px;border-bottom:1px solid #edf0ec;white-space:nowrap}th{color:#7b867f;font-weight:600}.status{display:inline-block;border-radius:20px;padding:5px 9px;font-size:11px;font-weight:700}.status.off{background:#f1f2ef;color:#7a817a}@media(max-width:760px){.admin-shell{display:block}.sidebar{width:100%;padding:14px}.side-brand{padding-bottom:14px}.sidebar nav{display:flex;overflow:auto}.sidebar nav a{white-space:nowrap}.logout{position:absolute;right:14px;top:14px;padding:8px;font-size:12px}.topbar{height:54px;padding:0 18px}.page-content{padding:22px 15px}.stats-grid,.form-grid{grid-template-columns:1fr}.form-grid h2,.span-all{grid-column:auto}.inline-form{display:block}.login-card{padding:26px}}
'''
}

for rel, content in FILES.items():
    path = ROOT / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    if rel == "src/pages/Publico.jsx" and path.exists():
        continue
    path.write_text(content, encoding="utf-8")
    print("Gerado:", rel)

pkg = ROOT / "package.json"
data = json.loads(pkg.read_text(encoding="utf-8")) if pkg.exists() else {"name":"quadrante-frontend","version":"1.0.0","private":True,"type":"module"}
data.setdefault("scripts", {}).update({"dev":"vite","build":"vite build","preview":"vite preview"})
data.setdefault("dependencies", {}).update({"axios":"^1.7.9","react":"^19.0.0","react-dom":"^19.0.0","react-router-dom":"^7.1.1"})
data.setdefault("devDependencies", {}).setdefault("vite", "^6.0.5")
pkg.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print("package.json atualizado.")
print("A página pública existente não foi alterada.")

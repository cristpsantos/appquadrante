import { NavLink, Route, Routes, Link } from 'react-router-dom';
import { Home, LayoutDashboard, Menu, X } from 'lucide-react';
import { useState } from 'react';
import Publico from './pages/Publico';
import Admin from './pages/Admin';

export default function App() {
  const [menuAberto, setMenuAberto] = useState(false);
  return <div className="app-shell">
    <header className="topbar">
      <Link to="/" className="brand"><span className="brand-mark">Q</span><span>QUADRANTE<small>Encontro de Casais</small></span></Link>
      <button className="menu-toggle" onClick={() => setMenuAberto(!menuAberto)} aria-label="Abrir menu">{menuAberto ? <X/> : <Menu/>}</button>
      <nav className={menuAberto ? 'nav open' : 'nav'}>
        <NavLink to="/" onClick={() => setMenuAberto(false)}><Home size={17}/> Inscrição</NavLink>
        <NavLink to="/admin" onClick={() => setMenuAberto(false)}><LayoutDashboard size={17}/> Administração</NavLink>
      </nav>
    </header>
    <main><Routes><Route path="/" element={<Publico/>}/><Route path="/admin/*" element={<Admin/>}/><Route path="*" element={<div className="panel"><h2>Página não encontrada</h2><Link to="/">Voltar ao início</Link></div>}/></Routes></main>
    <footer>Quadrante · Sistema de inscrições e organização do Encontro de Casais</footer>
  </div>;
}

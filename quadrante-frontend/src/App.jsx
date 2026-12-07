
import { NavLink, Route, Routes, Link, Navigate, useNavigate, useLocation } from 'react-router-dom';
import { Home, LayoutDashboard, Menu, X, LockKeyhole } from 'lucide-react';
import { useState } from 'react';

import Publico from './pages/Publico';
import Admin from './pages/Admin';

function LoginAdmin() {
  const navigate = useNavigate();
  const [usuario, setUsuario] = useState('');
  const [senha, setSenha] = useState('');
  const [erro, setErro] = useState('');

  function entrar(e) {
    e.preventDefault();

    if (usuario === 'admin' && senha === 'Quadrante@2027') {
      sessionStorage.setItem('quadrante_admin', 'true');
      navigate('/admin', { replace: true });
    } else {
      setErro('Usuário ou senha incorretos.');
    }
  }

  return (
    <section className="panel admin-login" style={{ maxWidth: '420px', margin: '50px auto' }}>
      <div style={{ textAlign: 'center', marginBottom: '25px' }}>
        <LockKeyhole size={36} />
        <h1>Acesso administrativo</h1>
        <p>Entre com suas credenciais para continuar.</p>
      </div>

      <form onSubmit={entrar}>
        <label className="field">
          Usuário
          <input
            required
            value={usuario}
            onChange={e => setUsuario(e.target.value)}
            autoComplete="username"
          />
        </label>

        <label className="field">
          Senha
          <input
            required
            type="password"
            value={senha}
            onChange={e => setSenha(e.target.value)}
            autoComplete="current-password"
          />
        </label>

        {erro && <div className="alert error">{erro}</div>}

        <button className="button primary" type="submit" style={{ width: '100%' }}>
          Entrar
        </button>
      </form>
    </section>
  );
}

function RotaProtegida() {
  const autenticado = sessionStorage.getItem('quadrante_admin') === 'true';
  const location = useLocation();

  if (!autenticado) {
    return <Navigate to="/admin/login" replace state={{ from: location }} />;
  }

  return <Admin />;
}

export default function App() {
  const [menuAberto, setMenuAberto] = useState(false);

  return (
    <div className="app-shell">
      <header className="topbar">
        <Link to="/" className="brand">
          <span className="brand-mark">Q</span>
          <span>
            QUADRANTE
            <small>Encontro de Casais</small>
          </span>
        </Link>

        <button
          className="menu-toggle"
          onClick={() => setMenuAberto(!menuAberto)}
          aria-label="Abrir menu"
        >
          {menuAberto ? <X /> : <Menu />}
        </button>

        <nav className={menuAberto ? 'nav open' : 'nav'}>
          <NavLink to="/" onClick={() => setMenuAberto(false)}>
            <Home size={17} /> Inscrição
          </NavLink>

          <NavLink to="/admin" onClick={() => setMenuAberto(false)}>
            <LayoutDashboard size={17} /> Administração
          </NavLink>
        </nav>
      </header>

      <main>
        <Routes>
          <Route path="/" element={<Publico />} />

          <Route path="/admin/login" element={<LoginAdmin />} />

          <Route path="/admin/*" element={<RotaProtegida />} />

          <Route
            path="*"
            element={
              <div className="panel">
                <h2>Página não encontrada</h2>
                <Link to="/">Voltar ao início</Link>
              </div>
            }
          />
        </Routes>
      </main>

      <footer>
        Quadrante · Sistema de inscrições e organização do Encontro de Casais
      </footer>
    </div>
  );
}

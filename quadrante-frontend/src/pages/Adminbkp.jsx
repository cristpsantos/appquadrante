
import { useEffect, useState } from 'react';
import {
  AlertTriangle,
  RefreshCw,
  Plus,
  Trash2
} from 'lucide-react';

import api, { mensagemErro } from '../services/api';

const abas = [
  'Visão geral',
  'Encontros',
  'Equipes',
  'Inscrições',
  'Alocações',
  'Coordenações'
];

const encontroInicial = {
  nome: '',
  numero_edicao: '',
  ano: '',
  inscricoes_abertas: false
};

export default function Admin() {
  const [aba, setAba] = useState('Visão geral');

  const [encontros, setEncontros] = useState([]);
  const [equipes, setEquipes] = useState([]);
  const [inscricoes, setInscricoes] = useState([]);
  const [alocacoes, setAlocacoes] = useState([]);
  const [coordenacoes, setCoordenacoes] = useState([]);

  const [erro, setErro] = useState('');
  const [sucesso, setSucesso] = useState('');

  const [novoEncontro, setNovoEncontro] = useState(encontroInicial);
  const [novaEquipe, setNovaEquipe] = useState('');

  const [busy, setBusy] = useState(false);

  useEffect(() => {
    carregar();
  }, []);

  async function carregar() {
    setBusy(true);
    setErro('');

    try {
      const [a, b, c, d, e] = await Promise.all([
        api.get('/encontros'),
        api.get('/equipes'),
        api.get('/inscricoes/'),
        api.get('/alocacoes-equipes/'),
        api.get('/coordenacoes-equipes/')
      ]);

      setEncontros(a.data || []);
      setEquipes(b.data || []);
      setInscricoes(c.data || []);
      setAlocacoes(d.data || []);
      setCoordenacoes(e.data || []);

    } catch (err) {
      setErro('Falha ao carregar os dados: ' + mensagemErro(err));
    } finally {
      setBusy(false);
    }
  }

  async function criarEncontro(e) {
    e.preventDefault();
    setErro('');
    setSucesso('');

    try {
      await api.post('/encontros', {
        ...novoEncontro,
        numero_edicao: Number(novoEncontro.numero_edicao),
        ano: Number(novoEncontro.ano)
      });

      setNovoEncontro({ ...encontroInicial });
      setSucesso('Encontro criado com sucesso.');

      await carregar();

    } catch (err) {
      setErro(mensagemErro(err));
    }
  }

  async function alternarAbertura(item) {
    setErro('');
    setSucesso('');

    try {
      const novoStatus = !item.inscricoes_abertas;

      await api.patch(`/encontros/${item.id}`, {
        nome: item.nome,
        numero_edicao: item.numero_edicao,
        ano: item.ano,
        inscricoes_abertas: novoStatus
      });

      setSucesso(
        novoStatus
          ? 'Inscrições abertas com sucesso.'
          : 'Inscrições fechadas com sucesso.'
      );

      await carregar();

    } catch (err) {
      setErro(mensagemErro(err));
    }
  }

  async function criarEquipe(e) {
    e.preventDefault();
    setErro('');
    setSucesso('');

    try {
      await api.post('/equipes', { nome: novaEquipe });

      setNovaEquipe('');
      setSucesso('Equipe criada com sucesso.');

      await carregar();

    } catch (err) {
      setErro(mensagemErro(err));
    }
  }

  async function excluirEquipe(id) {
    if (!confirm('Deseja realmente excluir esta equipe?')) return;

    setErro('');
    setSucesso('');

    try {
      await api.delete(`/equipes/${id}`);

      setSucesso('Equipe excluída com sucesso.');

      await carregar();

    } catch (err) {
      setErro(mensagemErro(err));
    }
  }

  const contadores = [
    ['Encontros', encontros.length],
    ['Equipes cadastradas', equipes.length],
    ['Inscrições', inscricoes.length],
    ['Alocações', alocacoes.length],
    ['Coordenações', coordenacoes.length]
  ];

  return (
    <section className="admin-page">

      <div className="admin-title">
        <div>
          <span className="eyebrow">PAINEL ADMINISTRATIVO</span>
          <h1>Organização do encontro</h1>
          <p>Consulte e gerencie os dados cadastrados na API.</p>
        </div>

        <button
          className="button secondary"
          onClick={carregar}
          disabled={busy}
        >
          <RefreshCw size={16} />
          Atualizar
        </button>
      </div>

      <div className="alert warning">
        <AlertTriangle />
        <span>
          <strong>Acesso administrativo ainda sem autenticação.</strong>
          {' '}Esta tela não deve ser publicada na internet antes de
          implementar login e autorização no backend.
        </span>
      </div>

      <div className="admin-tabs">
        {abas.map(x => (
          <button
            key={x}
            className={aba === x ? 'active' : ''}
            onClick={() => {
              setAba(x);
              setErro('');
              setSucesso('');
            }}
          >
            {x}
          </button>
        ))}
      </div>

      {erro && <div className="alert error">{erro}</div>}
      {sucesso && <div className="alert success">{sucesso}</div>}

      {aba === 'Visão geral' && (
        <>
          <div className="stats-grid">
            {contadores.map(([label, n]) => (
              <div className="stat-card" key={label}>
                <span>{label}</span>
                <strong>{n}</strong>
              </div>
            ))}
          </div>

          <div className="panel">
            <h2>Encontros cadastrados</h2>

            <TabelaEncontros
              encontros={encontros}
              onAlternar={alternarAbertura}
            />
          </div>
        </>
      )}

      {aba === 'Encontros' && (
        <div className="panel">
          <h2>Novo encontro</h2>

          <form className="form-grid" onSubmit={criarEncontro}>

            <label className="field">
              Nome
              <input
                required
                minLength="3"
                value={novoEncontro.nome}
                onChange={e =>
                  setNovoEncontro({
                    ...novoEncontro,
                    nome: e.target.value
                  })
                }
              />
            </label>

            <label className="field">
              Número da edição
              <input
                required
                type="number"
                min="1"
                value={novoEncontro.numero_edicao}
                onChange={e =>
                  setNovoEncontro({
                    ...novoEncontro,
                    numero_edicao: e.target.value
                  })
                }
              />
            </label>

            <label className="field">
              Ano
              <input
                required
                type="number"
                min="2001"
                value={novoEncontro.ano}
                onChange={e =>
                  setNovoEncontro({
                    ...novoEncontro,
                    ano: e.target.value
                  })
                }
              />
            </label>

            <label className="field">
              <span>Inscrições abertas?</span>
              <input
                type="checkbox"
                checked={novoEncontro.inscricoes_abertas}
                onChange={e =>
                  setNovoEncontro({
                    ...novoEncontro,
                    inscricoes_abertas: e.target.checked
                  })
                }
              />
            </label>

            <button
              className="button primary"
              type="submit"
              disabled={busy}
            >
              <Plus size={16} />
              Criar encontro
            </button>

          </form>

          <h2 className="subheading">Encontros existentes</h2>

          <TabelaEncontros
            encontros={encontros}
            onAlternar={alternarAbertura}
          />
        </div>
      )}

      {aba === 'Equipes' && (
        <div className="panel">
          <h2>Cadastrar equipe</h2>

          <form className="inline-form" onSubmit={criarEquipe}>
            <input
              required
              placeholder="Nome da equipe"
              value={novaEquipe}
              onChange={e => setNovaEquipe(e.target.value)}
            />

            <button className="button primary" type="submit">
              <Plus size={16} />
              Adicionar
            </button>
          </form>

          <h2 className="subheading">Equipes</h2>

          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Nome</th>
                  <th>Status</th>
                  <th></th>
                </tr>
              </thead>

              <tbody>
                {equipes.map(x => (
                  <tr key={x.id}>
                    <td>{x.nome}</td>
                    <td>{x.ativo ? 'Ativa' : 'Inativa'}</td>
                    <td>
                      <button
                        className="icon-button danger-text"
                        onClick={() => excluirEquipe(x.id)}
                        title="Excluir"
                      >
                        <Trash2 size={16} />
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {aba === 'Inscrições' && (
        <div className="panel">
          <h2>Inscrições registradas</h2>

          <p className="helper">
            A API retorna os IDs relacionados; para exibir nomes completos
            e gerar relatórios será necessário um endpoint administrativo
            consolidado.
          </p>

          <TabelaGenerica
            itens={inscricoes}
            colunas={[
              'id',
              'encontro_id',
              'equipe_encontro_id',
              'tipo_participacao',
              'pessoa_id',
              'vinculo_conjugal_id'
            ]}
          />
        </div>
      )}

      {aba === 'Alocações' && (
        <div className="panel">
          <h2>Alocações de equipes</h2>

          <TabelaGenerica
            itens={alocacoes}
            colunas={[
              'id',
              'equipe_encontro_id',
              'tipo_alocacao',
              'pessoa_id',
              'vinculo_conjugal_id'
            ]}
          />
        </div>
      )}

      {aba === 'Coordenações' && (
        <div className="panel">
          <h2>Coordenações de equipes</h2>

          <TabelaGenerica
            itens={coordenacoes}
            colunas={[
              'id',
              'equipe_encontro_id',
              'pessoa_id',
              'vinculo_conjugal_id'
            ]}
          />
        </div>
      )}

      {busy && <p className="helper">Carregando dados...</p>}

    </section>
  );
}

function TabelaEncontros({ encontros, onAlternar }) {
  return (
    <div className="table-wrap">
      <table>
        <thead>
          <tr>
            <th>Encontro</th>
            <th>Edição</th>
            <th>Ano</th>
            <th>Inscrições</th>
            <th>Ação</th>
          </tr>
        </thead>

        <tbody>
          {encontros.map(x => (
            <tr key={x.id}>
              <td>{x.nome}</td>
              <td>{x.numero_edicao}</td>
              <td>{x.ano}</td>

              <td>
                <span
                  className={
                    x.inscricoes_abertas ? 'status open' : 'status'
                  }
                >
                  {x.inscricoes_abertas ? 'Abertas' : 'Fechadas'}
                </span>
              </td>

              <td>
                <button
                  className="button secondary"
                  onClick={() => onAlternar(x)}
                >
                  {x.inscricoes_abertas
                    ? 'Fechar inscrições'
                    : 'Abrir inscrições'}
                </button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>

      {!encontros.length && (
        <p className="empty">Nenhum encontro cadastrado.</p>
      )}
    </div>
  );
}

function TabelaGenerica({ itens, colunas }) {
  return (
    <div className="table-wrap">
      <table>
        <thead>
          <tr>
            {colunas.map(c => (
              <th key={c}>{c.replaceAll('_', ' ')}</th>
            ))}
          </tr>
        </thead>

        <tbody>
          {itens.map((item, i) => (
            <tr key={item.id || i}>
              {colunas.map(c => (
                <td key={c}>{item[c] ?? '—'}</td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>

      {!itens.length && (
        <p className="empty">Nenhum registro encontrado.</p>
      )}
    </div>
  );
}

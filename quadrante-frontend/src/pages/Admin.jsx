import { useEffect, useState } from 'react';
import {
  AlertTriangle,
  RefreshCw,
  Plus,
  Trash2,
  Pencil
} from 'lucide-react';

import api, { mensagemErro } from '../services/api';

const abas = [
  'Visão geral',
  'Encontros',
  'Equipes',
  'Inscrições',
  'Alocação nas equipes',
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
  const [pessoas, setPessoas] = useState([]);
  const [vinculos, setVinculos] = useState([]);
  const [filtroEncontro, setFiltroEncontro] = useState('');
  const [filtroInscricaoEncontro, setFiltroInscricaoEncontro] = useState('');
  const [buscaInscricaoNome, setBuscaInscricaoNome] = useState('');
  const [filtroInscricaoEquipe, setFiltroInscricaoEquipe] = useState('');
  const [tipoAlocacao, setTipoAlocacao] = useState('Individual');
  const [pessoaSelecionada, setPessoaSelecionada] = useState('');
  const [vinculoSelecionado, setVinculoSelecionado] = useState('');
  const [equipeSelecionada, setEquipeSelecionada] = useState('');
  const [editandoAlocacao, setEditandoAlocacao] = useState(null);
  const [coordenacoes, setCoordenacoes] = useState([]);
  const [filtroCoordenacaoEncontro, setFiltroCoordenacaoEncontro] = useState('');
  const [filtroCoordenacaoEquipe, setFiltroCoordenacaoEquipe] = useState('');
  const [buscaCoordenacaoNome, setBuscaCoordenacaoNome] = useState('');
  const [tipoCoordenacao, setTipoCoordenacao] = useState('Individual');
  const [pessoaCoordenacao, setPessoaCoordenacao] = useState('');
  const [vinculoCoordenacao, setVinculoCoordenacao] = useState('');
  const [encontroCoordenacao, setEncontroCoordenacao] = useState('');
  const [equipeCoordenacao, setEquipeCoordenacao] = useState('');
  const [editandoCoordenacao, setEditandoCoordenacao] = useState(null);

  const [erro, setErro] = useState('');
  const [sucesso, setSucesso] = useState('');

  const [novoEncontro, setNovoEncontro] = useState(encontroInicial);
  const [editandoEncontro, setEditandoEncontro] = useState(null);
  const [novaEquipe, setNovaEquipe] = useState('');
  const [editandoEquipe, setEditandoEquipe] = useState(null);

  const [busy, setBusy] = useState(false);

  useEffect(() => {
    carregar();
  }, []);

  useEffect(() => {
    if (!encontros.length) return;
    const encontroSelecionadoExiste = encontros.some(
      x => String(x.id) === String(filtroInscricaoEncontro)
    );
    if (!filtroInscricaoEncontro || !encontroSelecionadoExiste) {
      const atual = encontros.find(x => x.inscricoes_abertas) ||
        [...encontros].sort((a, b) =>
          (Number(b.ano) - Number(a.ano)) ||
          (Number(b.numero_edicao) - Number(a.numero_edicao))
        )[0];
      if (atual) setFiltroInscricaoEncontro(String(atual.id));
    }
  }, [encontros, filtroInscricaoEncontro]);

  async function carregar() {
    setBusy(true);
    setErro('');

    try {
      // Primeiro carrega os cinco recursos que já eram utilizados pelo painel.
      // Mantemos os caminhos originais para não alterar o funcionamento das abas existentes.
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

      // As consultas auxiliares da aba de alocação são independentes.
      // Uma falha aqui não impede o restante do painel de funcionar.
      const resultadosAuxiliares = await Promise.allSettled([
        api.get('/pessoas'),
        api.get('/vinculos-conjugais')
      ]);

      const [pessoasResult, vinculosResult] = resultadosAuxiliares;

      if (pessoasResult.status === 'fulfilled') {
        setPessoas(pessoasResult.value.data || []);
      } else {
        setPessoas([]);
        console.error('Falha ao carregar pessoas:', pessoasResult.reason);
      }

      if (vinculosResult.status === 'fulfilled') {
        setVinculos(vinculosResult.value.data || []);
      } else {
        setVinculos([]);
        console.error('Falha ao carregar vínculos conjugais:', vinculosResult.reason);
      }

      const falhasAuxiliares = resultadosAuxiliares.filter(x => x.status === 'rejected').length;
      if (falhasAuxiliares) {
        setErro(`Os dados principais foram carregados, mas ${falhasAuxiliares} consulta(s) auxiliar(es) da aba Alocação nas equipes falharam. Consulte o console do navegador.`);
      }

    } catch (err) {
      setErro('Falha ao carregar os dados: ' + mensagemErro(err));
    } finally {
      setBusy(false);
    }
  }

  useEffect(() => {
    if (!encontros.length) return;
    const existe = encontros.some(x => String(x.id) === String(filtroCoordenacaoEncontro));
    if (!filtroCoordenacaoEncontro || !existe) {
      const atual = encontros.find(x => x.inscricoes_abertas) ||
        [...encontros].sort((a, b) =>
          (Number(b.ano) - Number(a.ano)) ||
          (Number(b.numero_edicao) - Number(a.numero_edicao))
        )[0];
      if (atual) setFiltroCoordenacaoEncontro(String(atual.id));
    }
  }, [encontros, filtroCoordenacaoEncontro]);

  async function criarEncontro(e) {
    e.preventDefault();
    setErro('');
    setSucesso('');

    try {
      const payload = {
        ...novoEncontro,
        numero_edicao: Number(novoEncontro.numero_edicao),
        ano: Number(novoEncontro.ano)
      };

      if (editandoEncontro) {
        await api.patch(`/encontros/${editandoEncontro}`, payload);
        setSucesso('Encontro atualizado com sucesso.');
      } else {
        await api.post('/encontros', payload);
        setSucesso('Encontro criado com sucesso.');
      }

      setEditandoEncontro(null);
      setNovoEncontro({ ...encontroInicial });

      await carregar();

    } catch (err) {
      setErro(mensagemErro(err));
    }
  }

  function iniciarEdicaoEncontro(item) {
    setEditandoEncontro(item.id);
    setNovoEncontro({
      nome: item.nome,
      numero_edicao: String(item.numero_edicao),
      ano: String(item.ano),
      inscricoes_abertas: item.inscricoes_abertas
    });
    setErro('');
    setSucesso('');
  }

  function cancelarEdicaoEncontro() {
    setEditandoEncontro(null);
    setNovoEncontro({ ...encontroInicial });
  }

  async function excluirEncontro(id) {
    if (!confirm('Deseja realmente excluir este encontro? Se houver inscrições, alocações ou coordenações vinculadas, a API impedirá a exclusão.')) return;
    setErro('');
    setSucesso('');
    try {
      await api.delete(`/encontros/${id}`);
      setSucesso('Encontro excluído com sucesso.');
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
      if (editandoEquipe) {
        await api.patch(`/equipes/${editandoEquipe}`, { nome: novaEquipe.trim() });
        setSucesso('Equipe alterada com sucesso.');
      } else {
        await api.post('/equipes', { nome: novaEquipe.trim() });
        setSucesso('Equipe criada com sucesso.');
      }

      setNovaEquipe('');
      setEditandoEquipe(null);
      await carregar();

    } catch (err) {
      setErro(mensagemErro(err));
    }
  }

  function iniciarEdicaoEquipe(item) {
    setEditandoEquipe(item.id);
    setNovaEquipe(item.nome);
    setErro('');
    setSucesso('');
  }

  function cancelarEdicaoEquipe() {
    setEditandoEquipe(null);
    setNovaEquipe('');
  }

  async function alternarStatusEquipe(item) {
    setErro('');
    setSucesso('');

    try {
      await api.patch(`/equipes/${item.id}`, { ativo: !item.ativo });
      setSucesso(item.ativo ? 'Equipe desativada.' : 'Equipe ativada.');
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

  function nomePessoa(id, lista = pessoas) {
    return lista.find(x => String(x.id) === String(id))?.nome_completo || `Pessoa ${id ?? ''}`;
  }

  function nomeCasal(id, listaVinculos = vinculos, listaPessoas = pessoas) {
    const v = listaVinculos.find(x => String(x.id) === String(id));
    return v ? `${nomePessoa(v.pessoa_feminina_id, listaPessoas)} e ${nomePessoa(v.pessoa_masculina_id, listaPessoas)}` : `Casal ${id ?? ''}`;
  }

  async function salvarAlocacao(e) {
    e.preventDefault(); setErro(''); setSucesso('');
    const payload = { encontro_id: Number(filtroEncontro), equipe_id: Number(equipeSelecionada), tipo_alocacao: tipoAlocacao, pessoa_id: tipoAlocacao === 'Individual' ? Number(pessoaSelecionada) : null, vinculo_conjugal_id: tipoAlocacao === 'Casal' ? Number(vinculoSelecionado) : null };
    try {
      if (editandoAlocacao) await api.patch(`/alocacoes-equipes/${editandoAlocacao.id}`, { equipe_id: payload.equipe_id });
      else await api.post('/alocacoes-equipes/', payload);
      setSucesso(editandoAlocacao ? 'Alocação adicional atualizada.' : 'Participante adicionado à equipe.');
      cancelarEdicao(); await carregar();
    } catch (err) { setErro(mensagemErro(err)); }
  }

  function iniciarEdicao(item) {
    setEditandoAlocacao(item); setFiltroEncontro(String(item.encontro_id)); setEquipeSelecionada(String(item.equipe_id));
    setTipoAlocacao(item.tipo_alocacao); setPessoaSelecionada(item.pessoa_id ? String(item.pessoa_id) : ''); setVinculoSelecionado(item.vinculo_conjugal_id ? String(item.vinculo_conjugal_id) : '');
    setErro(''); setSucesso('');
  }

  function cancelarEdicao() { setEditandoAlocacao(null); setEquipeSelecionada(''); setPessoaSelecionada(''); setVinculoSelecionado(''); }

  function limparFormularioCoordenacao() {
    setEditandoCoordenacao(null);
    setEncontroCoordenacao('');
    setEquipeCoordenacao('');
    setTipoCoordenacao('Individual');
    setPessoaCoordenacao('');
    setVinculoCoordenacao('');
  }

  async function salvarCoordenacao(e) {
    e.preventDefault();
    setErro('');
    setSucesso('');

    const payload = {
      encontro_id: Number(encontroCoordenacao),
      equipe_id: Number(equipeCoordenacao),
      pessoa_id: tipoCoordenacao === 'Individual' ? Number(pessoaCoordenacao) : null,
      vinculo_conjugal_id: tipoCoordenacao === 'Casal' ? Number(vinculoCoordenacao) : null
    };

    try {
      if (editandoCoordenacao) {
        // Envia os dois campos para permitir trocar individual por casal e vice-versa.
        await api.patch(`/coordenacoes-equipes/${editandoCoordenacao.id}`, {
          pessoa_id: payload.pessoa_id,
          vinculo_conjugal_id: payload.vinculo_conjugal_id
        });
        setSucesso('Responsável pela coordenação atualizado com sucesso.');
      } else {
        await api.post('/coordenacoes-equipes/', payload);
        setSucesso('Coordenação cadastrada com sucesso.');
      }

      limparFormularioCoordenacao();
      await carregar();
    } catch (err) {
      setErro(mensagemErro(err));
    }
  }

  function iniciarEdicaoCoordenacao(item) {
    setEditandoCoordenacao(item);
    setEncontroCoordenacao(String(item.encontro_id));
    setEquipeCoordenacao(String(item.equipe_id));
    if (item.vinculo_conjugal_id) {
      setTipoCoordenacao('Casal');
      setVinculoCoordenacao(String(item.vinculo_conjugal_id));
      setPessoaCoordenacao('');
    } else {
      setTipoCoordenacao('Individual');
      setPessoaCoordenacao(item.pessoa_id ? String(item.pessoa_id) : '');
      setVinculoCoordenacao('');
    }
    setErro('');
    setSucesso('');
  }

  async function excluirCoordenacao(item) {
    const participante = item.vinculo_conjugal_id
      ? nomeCasal(item.vinculo_conjugal_id)
      : nomePessoa(item.pessoa_id);
    const equipe = equipes.find(x => String(x.id) === String(item.equipe_id))?.nome || 'equipe';
    if (!confirm(`Excluir a coordenação de ${participante} na equipe ${equipe}?\\n\\nA inscrição e as demais participações dessa pessoa/casal serão preservadas.`)) return;

    setErro('');
    setSucesso('');
    try {
      await api.delete(`/coordenacoes-equipes/${item.id}`);
      setSucesso(`Coordenação de ${participante} excluída. A inscrição e as demais participações foram preservadas.`);
      if (editandoCoordenacao?.id === item.id) limparFormularioCoordenacao();
      await carregar();
    } catch (err) {
      setErro(mensagemErro(err));
    }
  }

  async function excluirInscricao(item) {
    const participante = item.tipo_participacao === 'Casal'
      ? nomeCasal(item.vinculo_conjugal_id)
      : nomePessoa(item.pessoa_id);

    const confirmar = confirm(
      `Excluir a inscrição de ${participante}?\\n\\n` +
      'Esta ação também removerá todas as alocações e coordenações dessa pessoa/casal em todas as equipes deste encontro. ' +
      'O cadastro das pessoas, o vínculo conjugal e os registros de outras edições serão preservados.'
    );
    if (!confirmar) return;

    setErro('');
    setSucesso('');
    try {
      await api.delete(`/inscricoes/${item.id}`);
      setSucesso(`Inscrição de ${participante} excluída, junto com suas alocações e coordenações neste encontro.`);
      await carregar();
    } catch (err) {
      setErro(mensagemErro(err));
    }
  }

  async function excluirAlocacaoAdicional(id) {
    if (!confirm('Excluir somente esta participação adicional? A inscrição original e as demais equipes serão preservadas.')) return;
    try { await api.delete(`/alocacoes-equipes/${id}`); setSucesso('Participação adicional excluída.'); await carregar(); }
    catch (err) { setErro(mensagemErro(err)); }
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
              onEditar={iniciarEdicaoEncontro}
              onExcluir={excluirEncontro}
            />
          </div>
        </>
      )}

      {aba === 'Encontros' && (
        <div className="panel">
          <h2>{editandoEncontro ? 'Editar encontro' : 'Novo encontro'}</h2>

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
              {editandoEncontro ? 'Salvar alterações' : 'Criar encontro'}
            </button>
            {editandoEncontro && (
              <button className="button secondary" type="button" onClick={cancelarEdicaoEncontro}>
                Cancelar edição
              </button>
            )}

          </form>

          <h2 className="subheading">Encontros existentes</h2>

          <TabelaEncontros
            encontros={encontros}
            onAlternar={alternarAbertura}
            onEditar={iniciarEdicaoEncontro}
            onExcluir={excluirEncontro}
          />
        </div>
      )}

      {aba === 'Equipes' && (
        <div className="panel">
          <h2>{editandoEquipe ? 'Alterar equipe' : 'Cadastrar equipe'}</h2>

          <form className="inline-form" onSubmit={criarEquipe}>
            <input
              required
              minLength="2"
              placeholder="Nome da equipe"
              value={novaEquipe}
              onChange={e => setNovaEquipe(e.target.value)}
            />

            <button className="button primary" type="submit" disabled={busy || !novaEquipe.trim()}>
              {editandoEquipe ? <Pencil size={16} /> : <Plus size={16} />}
              {editandoEquipe ? 'Salvar alteração' : 'Adicionar'}
            </button>
            {editandoEquipe && (
              <button className="button secondary" type="button" onClick={cancelarEdicaoEquipe}>
                Cancelar
              </button>
            )}
          </form>

          <h2 className="subheading">Equipes</h2>

          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Nome</th>
                  <th>Status</th>
                  <th>Ações</th>
                </tr>
              </thead>

              <tbody>
                {equipes.map(x => (
                  <tr key={x.id}>
                    <td>{x.nome}</td>
                    <td>{x.ativo ? 'Ativa' : 'Inativa'}</td>
                    <td>
                      <div className="form-actions">
                        <button
                          className="icon-button"
                          type="button"
                          title="Alterar nome"
                          onClick={() => iniciarEdicaoEquipe(x)}
                        >
                          <Pencil size={16} />
                        </button>
                        <button
                          className="button secondary"
                          type="button"
                          onClick={() => alternarStatusEquipe(x)}
                        >
                          {x.ativo ? 'Desativar' : 'Ativar'}
                        </button>
                        <button
                          className="icon-button danger-text"
                          type="button"
                          onClick={() => excluirEquipe(x.id)}
                          title="Excluir"
                        >
                          <Trash2 size={16} />
                        </button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
            {!equipes.length && <p className="empty">Nenhuma equipe cadastrada.</p>}
          </div>
        </div>
      )}

      {aba === 'Inscrições' && (
        <div className="panel">
          <h2>Inscrições do encontro</h2>
          <p className="helper">
            Consulte os participantes por edição. A edição atual com inscrições abertas é selecionada inicialmente; as anteriores continuam disponíveis para consulta histórica.
          </p>

          <div className="form-grid">
            <label className="field">
              Encontro / edição
              <select
                value={filtroInscricaoEncontro}
                onChange={e => setFiltroInscricaoEncontro(e.target.value)}
              >
                <option value="">Selecione a edição</option>
                {[...encontros]
                  .sort((a, b) => (Number(b.ano) - Number(a.ano)) || (Number(b.numero_edicao) - Number(a.numero_edicao)))
                  .map(x => (
                    <option key={x.id} value={x.id}>
                      {x.nome} — {x.numero_edicao}ª edição / {x.ano}
                      {x.inscricoes_abertas ? ' (atual)' : ''}
                    </option>
                  ))}
              </select>
            </label>

            <label className="field">
              Pesquisar pessoa ou casal
              <input
                type="search"
                placeholder="Digite o nome..."
                value={buscaInscricaoNome}
                onChange={e => setBuscaInscricaoNome(e.target.value)}
              />
            </label>

            <label className="field">
              Filtrar por equipe
              <select
                value={filtroInscricaoEquipe}
                onChange={e => setFiltroInscricaoEquipe(e.target.value)}
              >
                <option value="">Todas as equipes</option>
                {equipes.map(x => (
                  <option key={x.id} value={x.id}>{x.nome}</option>
                ))}
              </select>
            </label>
          </div>

          <TabelaInscricoes
            inscricoes={inscricoes.filter(x => {
              const encontroOk = filtroInscricaoEncontro && String(x.encontro_id) === String(filtroInscricaoEncontro);
              const equipeOk = !filtroInscricaoEquipe || String(x.equipe_id) === String(filtroInscricaoEquipe);
              const nome = x.tipo_participacao === 'Casal'
                ? nomeCasal(x.vinculo_conjugal_id)
                : nomePessoa(x.pessoa_id);
              const nomeOk = !buscaInscricaoNome.trim() || nome.toLocaleLowerCase('pt-BR').includes(buscaInscricaoNome.trim().toLocaleLowerCase('pt-BR'));
              return encontroOk && equipeOk && nomeOk;
            })}
            encontros={encontros}
            equipes={equipes}
            nomePessoa={nomePessoa}
            nomeCasal={nomeCasal}
            onExcluir={excluirInscricao}
          />
        </div>
      )}

      {aba === 'Alocação nas equipes' && (
        <div className="panel">
          <h2>Alocação nas equipes</h2>
          <p className="helper">A inscrição original é preservada. Aqui você administra participações adicionais, que podem ser incluídas em várias equipes, corrigidas ou removidas individualmente.</p>

          <form className="form-grid" onSubmit={salvarAlocacao}>
            <label className="field">Encontro
              <select required value={filtroEncontro} onChange={e => { setFiltroEncontro(e.target.value); setEquipeSelecionada(''); }}>
                <option value="">Selecione o encontro</option>
                {encontros.map(x => <option key={x.id} value={x.id}>{x.nome} — {x.ano}</option>)}
              </select>
            </label>
            <label className="field">Equipe
              <select required value={equipeSelecionada} onChange={e => setEquipeSelecionada(e.target.value)}>
                <option value="">Selecione a equipe</option>
                {equipes.filter(x => x.ativo).map(x => <option key={x.id} value={x.id}>{x.nome}</option>)}
              </select>
            </label>
            <label className="field">Participação
              <select disabled={!!editandoAlocacao} value={tipoAlocacao} onChange={e => { setTipoAlocacao(e.target.value); setPessoaSelecionada(''); setVinculoSelecionado(''); }}>
                <option value="Individual">Individual</option><option value="Casal">Casal</option>
              </select>
            </label>
            {tipoAlocacao === 'Individual' ? (
              <label className="field">Pessoa
                <select disabled={!!editandoAlocacao} required value={pessoaSelecionada} onChange={e => setPessoaSelecionada(e.target.value)}>
                  <option value="">Selecione a pessoa</option>
                  {pessoas.map(x => <option key={x.id} value={x.id}>{x.nome_completo}</option>)}
                </select>
              </label>
            ) : (
              <label className="field">Casal
                <select disabled={!!editandoAlocacao} required value={vinculoSelecionado} onChange={e => setVinculoSelecionado(e.target.value)}>
                  <option value="">Selecione o casal</option>
                  {vinculos.filter(x => x.ativo).map(x => <option key={x.id} value={x.id}>{nomePessoa(x.pessoa_feminina_id, pessoas)} e {nomePessoa(x.pessoa_masculina_id, pessoas)}</option>)}
                </select>
              </label>
            )}
            <div className="form-actions">
              <button className="button primary" type="submit" disabled={busy || !filtroEncontro || !equipeSelecionada || (tipoAlocacao === 'Individual' ? !pessoaSelecionada : !vinculoSelecionado)}><Plus size={16}/>{editandoAlocacao ? 'Salvar alteração' : 'Adicionar à equipe'}</button>
              {editandoAlocacao && <button className="button secondary" type="button" onClick={cancelarEdicao}>Cancelar edição</button>}
            </div>
          </form>

          <h2 className="subheading">Participantes por equipe</h2>
          <div className="table-wrap"><table><thead><tr><th>Encontro</th><th>Equipe</th><th>Participante(s)</th><th>Tipo</th><th>Origem</th><th>Ações</th></tr></thead><tbody>
            {alocacoes.filter(x => !filtroEncontro || String(x.encontro_id) === String(filtroEncontro)).map(x => <tr key={x.id}><td>{x.nome_encontro || x.ano || '—'}</td><td>{x.nome_equipe || x.equipe_id}</td><td>{x.nome_participantes || (x.tipo_alocacao === 'Individual' ? nomePessoa(x.pessoa_id, pessoas) : nomeCasal(x.vinculo_conjugal_id, vinculos, pessoas))}</td><td>{x.tipo_alocacao}</td><td><span className="status">{x.origem || 'Adicional'}</span></td><td>{x.origem === 'Inscrição original' ? <span className="helper">Gerenciar em Inscrições</span> : <><button className="button secondary" type="button" onClick={() => iniciarEdicao(x)}>Alterar equipe</button> <button className="icon-button danger-text" type="button" title="Excluir alocação adicional" onClick={() => excluirAlocacaoAdicional(x.id)}><Trash2 size={16}/></button></>}</td></tr>)}
          </tbody></table>{!alocacoes.filter(x => !filtroEncontro || String(x.encontro_id) === String(filtroEncontro)).length && <p className="empty">Nenhuma alocação encontrada para este encontro.</p>}</div>
        </div>
      )}

      {aba === 'Coordenações' && (
        <div className="panel">
          <h2>{editandoCoordenacao ? 'Alterar responsável pela coordenação' : 'Cadastrar coordenação de equipe'}</h2>
          <p className="helper">
            Cada equipe pode ter uma coordenação por edição. O coordenador ou casal coordenador
            também será considerado na composição da equipe. Excluir uma coordenação não remove
            a inscrição nem outras participações.
          </p>

          <form className="form-grid" onSubmit={salvarCoordenacao}>
            <label className="field">
              Encontro / edição
              <select
                required
                disabled={!!editandoCoordenacao}
                value={encontroCoordenacao}
                onChange={e => setEncontroCoordenacao(e.target.value)}
              >
                <option value="">Selecione o encontro</option>
                {[...encontros]
                  .sort((a, b) => (Number(b.ano) - Number(a.ano)) || (Number(b.numero_edicao) - Number(a.numero_edicao)))
                  .map(x => (
                    <option key={x.id} value={x.id}>
                      {x.nome} — {x.numero_edicao}ª edição / {x.ano}
                    </option>
                  ))}
              </select>
            </label>

            <label className="field">
              Equipe
              <select
                required
                disabled={!!editandoCoordenacao}
                value={equipeCoordenacao}
                onChange={e => setEquipeCoordenacao(e.target.value)}
              >
                <option value="">Selecione a equipe</option>
                {equipes.filter(x => x.ativo).map(x => (
                  <option key={x.id} value={x.id}>{x.nome}</option>
                ))}
              </select>
            </label>

            <label className="field">
              Tipo de coordenação
              <select
                value={tipoCoordenacao}
                onChange={e => {
                  setTipoCoordenacao(e.target.value);
                  setPessoaCoordenacao('');
                  setVinculoCoordenacao('');
                }}
              >
                <option value="Individual">Individual</option>
                <option value="Casal">Casal</option>
              </select>
            </label>

            {tipoCoordenacao === 'Individual' ? (
              <label className="field">
                Pessoa responsável
                <select required value={pessoaCoordenacao} onChange={e => setPessoaCoordenacao(e.target.value)}>
                  <option value="">Selecione a pessoa</option>
                  {pessoas.map(x => (
                    <option key={x.id} value={x.id}>{x.nome_completo}</option>
                  ))}
                </select>
              </label>
            ) : (
              <label className="field">
                Casal responsável
                <select required value={vinculoCoordenacao} onChange={e => setVinculoCoordenacao(e.target.value)}>
                  <option value="">Selecione o casal</option>
                  {vinculos.filter(x => x.ativo).map(x => (
                    <option key={x.id} value={x.id}>
                      {nomePessoa(x.pessoa_feminina_id)} e {nomePessoa(x.pessoa_masculina_id)}
                    </option>
                  ))}
                </select>
              </label>
            )}

            <div className="form-actions">
              <button
                className="button primary"
                type="submit"
                disabled={busy || !encontroCoordenacao || !equipeCoordenacao ||
                  (tipoCoordenacao === 'Individual' ? !pessoaCoordenacao : !vinculoCoordenacao)}
              >
                {editandoCoordenacao ? <Pencil size={16} /> : <Plus size={16} />}
                {editandoCoordenacao ? 'Salvar alteração' : 'Adicionar coordenação'}
              </button>
              {editandoCoordenacao && (
                <button className="button secondary" type="button" onClick={limparFormularioCoordenacao}>
                  Cancelar edição
                </button>
              )}
            </div>
          </form>

          <h2 className="subheading">Coordenações cadastradas</h2>
          <div className="form-grid">
            <label className="field">
              Filtrar por encontro
              <select value={filtroCoordenacaoEncontro} onChange={e => setFiltroCoordenacaoEncontro(e.target.value)}>
                <option value="">Todos os encontros</option>
                {[...encontros]
                  .sort((a, b) => (Number(b.ano) - Number(a.ano)) || (Number(b.numero_edicao) - Number(a.numero_edicao)))
                  .map(x => <option key={x.id} value={x.id}>{x.nome} — {x.ano}</option>)}
              </select>
            </label>
            <label className="field">
              Filtrar por equipe
              <select value={filtroCoordenacaoEquipe} onChange={e => setFiltroCoordenacaoEquipe(e.target.value)}>
                <option value="">Todas as equipes</option>
                {equipes.map(x => <option key={x.id} value={x.id}>{x.nome}</option>)}
              </select>
            </label>
            <label className="field">
              Pesquisar coordenador(a)
              <input
                type="search"
                placeholder="Digite o nome da pessoa ou casal..."
                value={buscaCoordenacaoNome}
                onChange={e => setBuscaCoordenacaoNome(e.target.value)}
              />
            </label>
          </div>

          <div className="table-wrap">
            <table>
              <thead>
                <tr><th>Encontro / edição</th><th>Equipe</th><th>Coordenador(a)</th><th>Tipo</th><th>Ações</th></tr>
              </thead>
              <tbody>
                {coordenacoes.filter(item => {
                  const encontroOk = !filtroCoordenacaoEncontro || String(item.encontro_id) === String(filtroCoordenacaoEncontro);
                  const equipeOk = !filtroCoordenacaoEquipe || String(item.equipe_id) === String(filtroCoordenacaoEquipe);
                  const nome = item.vinculo_conjugal_id
                    ? nomeCasal(item.vinculo_conjugal_id)
                    : nomePessoa(item.pessoa_id);
                  const nomeOk = !buscaCoordenacaoNome.trim() ||
                    nome.toLocaleLowerCase('pt-BR').includes(buscaCoordenacaoNome.trim().toLocaleLowerCase('pt-BR'));
                  return encontroOk && equipeOk && nomeOk;
                }).map(item => {
                  const encontro = encontros.find(x => String(x.id) === String(item.encontro_id));
                  const equipe = equipes.find(x => String(x.id) === String(item.equipe_id));
                  const participante = item.vinculo_conjugal_id
                    ? nomeCasal(item.vinculo_conjugal_id)
                    : nomePessoa(item.pessoa_id);
                  return (
                    <tr key={item.id}>
                      <td>{encontro ? `${encontro.nome} — ${encontro.numero_edicao}ª edição / ${encontro.ano}` : `Encontro ${item.encontro_id}`}</td>
                      <td>{equipe?.nome || `Equipe ${item.equipe_id}`}</td>
                      <td>{participante}</td>
                      <td>{item.vinculo_conjugal_id ? 'Casal' : 'Individual'}</td>
                      <td>
                        <div className="form-actions">
                          <button className="icon-button" type="button" title="Alterar coordenador(a)" onClick={() => iniciarEdicaoCoordenacao(item)}>
                            <Pencil size={16} />
                          </button>
                          <button className="icon-button danger-text" type="button" title="Excluir somente a coordenação" onClick={() => excluirCoordenacao(item)}>
                            <Trash2 size={16} />
                          </button>
                        </div>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
            {!coordenacoes.some(item => {
              const encontroOk = !filtroCoordenacaoEncontro || String(item.encontro_id) === String(filtroCoordenacaoEncontro);
              const equipeOk = !filtroCoordenacaoEquipe || String(item.equipe_id) === String(filtroCoordenacaoEquipe);
              const nome = item.vinculo_conjugal_id ? nomeCasal(item.vinculo_conjugal_id) : nomePessoa(item.pessoa_id);
              const nomeOk = !buscaCoordenacaoNome.trim() || nome.toLocaleLowerCase('pt-BR').includes(buscaCoordenacaoNome.trim().toLocaleLowerCase('pt-BR'));
              return encontroOk && equipeOk && nomeOk;
            }) && <p className="empty">Nenhuma coordenação encontrada para os filtros selecionados.</p>}
          </div>
        </div>
      )}

      {busy && <p className="helper">Carregando dados...</p>}

    </section>
  );
}

function TabelaEncontros({ encontros, onAlternar, onEditar, onExcluir }) {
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
                <div className="form-actions">
                  <button className="button secondary" onClick={() => onAlternar(x)}>
                    {x.inscricoes_abertas ? 'Fechar inscrições' : 'Abrir inscrições'}
                  </button>
                  <button className="icon-button" type="button" title="Editar encontro" onClick={() => onEditar(x)}>
                    <Pencil size={16} />
                  </button>
                  <button className="icon-button danger-text" type="button" title="Excluir encontro" onClick={() => onExcluir(x.id)}>
                    <Trash2 size={16} />
                  </button>
                </div>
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

function TabelaInscricoes({ inscricoes, encontros, equipes, nomePessoa, nomeCasal, onExcluir }) {
  return (
    <div className="table-wrap">
      <table>
        <thead>
          <tr>
            <th>Participante(s)</th>
            <th>Tipo</th>
            <th>Equipe</th>
            <th>Encontro</th>
            <th>Ações</th>
          </tr>
        </thead>
        <tbody>
          {inscricoes.map(item => {
            const encontro = encontros.find(x => String(x.id) === String(item.encontro_id));
            const equipe = equipes.find(x => String(x.id) === String(item.equipe_id));
            const participante = item.tipo_participacao === 'Casal'
              ? nomeCasal(item.vinculo_conjugal_id)
              : nomePessoa(item.pessoa_id);
            return (
              <tr key={item.id}>
                <td>{participante}</td>
                <td>{item.tipo_participacao}</td>
                <td>{equipe?.nome || 'Equipe não identificada'}</td>
                <td>{encontro ? `${encontro.nome} — ${encontro.ano}` : '—'}</td>
                <td>
                  <button
                    className="icon-button danger-text"
                    type="button"
                    title="Excluir inscrição e todos os vínculos neste encontro"
                    aria-label={`Excluir inscrição de ${participante}`}
                    onClick={() => onExcluir(item)}
                  >
                    <Trash2 size={16} />
                  </button>
                </td>
              </tr>
            );
          })}
        </tbody>
      </table>
      {!inscricoes.length && (
        <p className="empty">Nenhuma inscrição encontrada para os filtros selecionados.</p>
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


import { useEffect, useMemo, useState } from 'react';
import {
  CheckCircle2,
  HeartHandshake,
  Search,
  UserRound,
  Users,
  X
} from 'lucide-react';

import api, { mensagemErro } from '../services/api';
import { formatarCpf, somenteNumeros } from '../utils';

const pessoaVazia = {
  cpf: '',
  nome_completo: '',
  nome_cracha: '',
  sexo: '',
  data_nascimento: '',
  celular: '',
  profissao: ''
};

const campoPessoa = [
  ['nome_completo', 'Nome completo', 'text'],
  ['nome_cracha', 'Nome para o crachá', 'text'],
  ['data_nascimento', 'Data de nascimento', 'date'],
  ['celular', 'Celular com DDD', 'tel'],
  ['profissao', 'Profissão', 'text']
];

function CampoPessoa({ dados, setDados }) {
  return (
    <div className="form-grid">
      {campoPessoa.map(([key, label, type]) => (
        <label className="field" key={key}>
          {label}
          <input
            required
            type={type}
            value={dados[key] || ''}
            onChange={e =>
              setDados({ ...dados, [key]: e.target.value })
            }
          />
        </label>
      ))}

      <label className="field">
        Sexo
        <select
          required
          value={dados.sexo || ''}
          onChange={e =>
            setDados({ ...dados, sexo: e.target.value })
          }
        >
          <option value="">Selecione</option>
          <option value="Feminino">Feminino</option>
          <option value="Masculino">Masculino</option>
        </select>
      </label>
    </div>
  );
}

function ModalConfirmacao({ dados, fechar }) {
  if (!dados) return null;

  return (
    <div
      className="success-modal-overlay"
      role="presentation"
    >
      <div
        className="success-modal"
        role="dialog"
        aria-modal="true"
        aria-labelledby="titulo-confirmacao"
      >
        <div className="success-modal-icon">
          <CheckCircle2 size={64} strokeWidth={1.8} />
        </div>

        <h2 id="titulo-confirmacao">
          Inscrição realizada com sucesso!
        </h2>

        <p className="success-modal-intro">
          Sua inscrição foi confirmada e registrada.
        </p>

        <div className="success-modal-details">
          <div>
            <span>Encontro</span>
            <strong>{dados.encontro}</strong>
          </div>

          <div>
            <span>Participante(s)</span>
            <strong>{dados.participantes}</strong>
          </div>

          <div>
            <span>Equipe escolhida</span>
            <strong className="success-team">
              {dados.equipe}
            </strong>
          </div>
        </div>

        <p className="success-modal-reminder">
          Sua inscrição já foi realizada com sucesso!
        </p>

        <button
          type="button"
          className="button primary success-modal-button"
          onClick={fechar}
          autoFocus
        >
          OK, ENTENDI
        </button>

        <button
          type="button"
          className="success-modal-close"
          onClick={fechar}
          aria-label="Fechar confirmação"
        >
          <X size={22} />
        </button>
      </div>
    </div>
  );
}

export default function Publico() {
  const [encontro, setEncontro] = useState(null);
  const [erroEncontro, setErroEncontro] = useState('');
  const [equipes, setEquipes] = useState([]);
  const [equipeId, setEquipeId] = useState('');

  const [cpf, setCpf] = useState('');
  const [pessoa, setPessoa] = useState(null);
  const [novo, setNovo] = useState(false);
  const [dados, setDados] = useState(pessoaVazia);

  const [tipo, setTipo] = useState('Individual');

  const [cpfConjuge, setCpfConjuge] = useState('');
  const [conjuge, setConjuge] = useState(null);
  const [novoConjuge, setNovoConjuge] = useState(false);
  const [dadosConjuge, setDadosConjuge] = useState(pessoaVazia);
  const [vinculo, setVinculo] = useState(null);

  const [mensagem, setMensagem] = useState('');
  const [erro, setErro] = useState('');
  const [confirmacao, setConfirmacao] = useState(null);
  const [buscando, setBuscando] = useState(false);
  const [salvando, setSalvando] = useState(false);

  const opcoesEquipe = useMemo(() => equipes, [equipes]);

  useEffect(() => {
    carregarEncontro();
  }, []);

  async function carregarEncontro() {
    try {
      setErroEncontro('');

      const { data } = await api.get('/encontros');

      const abertos = (data || []).filter(
        item => item.inscricoes_abertas
      );

      if (abertos.length === 0) {
        setEncontro(null);
        return;
      }

      if (abertos.length > 1) {
        setEncontro(null);
        setErroEncontro(
          'Existe mais de um encontro com inscrições abertas. Entre em contato com a organização.'
        );
        return;
      }

      const encontroAtual = abertos[0];

      setEncontro(encontroAtual);
      await carregarEquipes(encontroAtual.id);

    } catch (e) {
      setErroEncontro(
        'Não foi possível carregar o encontro. Verifique se a API está ligada. ' +
        mensagemErro(e)
      );
    }
  }

  async function carregarEquipes(id) {
    try {
      const { data } = await api.get('/equipes-encontros/', {
        params: { encontro_id: id }
      });

      setEquipes(data || []);
      setEquipeId('');
    } catch (e) {
      setErroEncontro(mensagemErro(e));
    }
  }

  function limparDadosConjuge() {
    setCpfConjuge('');
    setConjuge(null);
    setNovoConjuge(false);
    setDadosConjuge(pessoaVazia);
    setVinculo(null);
  }

  async function consultarPessoa() {
    const numero = somenteNumeros(cpf);

    if (numero.length !== 11) {
      setErro('Informe um CPF com 11 números.');
      return;
    }

    setBuscando(true);
    setErro('');
    setMensagem('');
    setPessoa(null);
    setNovo(false);
    limparDadosConjuge();

    try {
      const { data: titular } = await api.get(`/pessoas/${numero}`);

      setPessoa(titular);
      setDados(titular);

      try {
        const { data: relacao } = await api.get(
          `/vinculos-conjugais/cpf/${numero}`
        );

        if (relacao.ativo) {
          const idConjuge =
            relacao.pessoa_feminina_id === titular.id
              ? relacao.pessoa_masculina_id
              : relacao.pessoa_feminina_id;

          const { data: pessoas } = await api.get('/pessoas');

          const pessoaConjuge = pessoas.find(
            item => item.id === idConjuge
          );

          if (pessoaConjuge) {
            setVinculo(relacao);
            setConjuge(pessoaConjuge);
            setDadosConjuge(pessoaConjuge);
            setCpfConjuge(pessoaConjuge.cpf);

            setMensagem(
              `Vínculo conjugal ativo localizado com ${pessoaConjuge.nome_completo}. Os dados dos dois serão reutilizados nesta edição.`
            );
          }
        }
      } catch (erroVinculo) {
        if (erroVinculo.response?.status !== 404) {
          throw erroVinculo;
        }
      }

    } catch (e) {
      if (e.response?.status === 404) {
        setNovo(true);
        setDados({ ...pessoaVazia, cpf: numero });
        setMensagem(
          'CPF ainda não cadastrado. Preencha os dados para continuar.'
        );
      } else {
        setErro(mensagemErro(e));
      }
    } finally {
      setBuscando(false);
    }
  }

  async function consultarConjuge() {
    const numero = somenteNumeros(cpfConjuge);

    if (numero.length !== 11) {
      setErro('Informe o CPF do cônjuge com 11 números.');
      return;
    }

    setBuscando(true);
    setErro('');
    setConjuge(null);
    setNovoConjuge(false);
    setVinculo(null);

    try {
      const { data } = await api.get(`/pessoas/${numero}`);

      setConjuge(data);
      setDadosConjuge(data);

      try {
        const { data: relacao } = await api.get(
          `/vinculos-conjugais/cpf/${numero}`
        );

        if (relacao.ativo) {
          setVinculo(relacao);
        }
      } catch (err) {
        if (err.response?.status !== 404) {
          throw err;
        }
      }

    } catch (e) {
      if (e.response?.status === 404) {
        setNovoConjuge(true);
        setDadosConjuge({
          ...pessoaVazia,
          cpf: numero
        });

        setMensagem(
          'O CPF do cônjuge ainda não está cadastrado. Preencha os dados dele(a).'
        );
      } else {
        setErro(mensagemErro(e));
      }
    } finally {
      setBuscando(false);
    }
  }

  async function salvarPessoa(form, existente, numeroCpf) {
    if (existente) return existente;

    const payload = {
      ...form,
      cpf: somenteNumeros(numeroCpf || form.cpf)
    };

    const { data } = await api.post('/pessoas', payload);

    return data;
  }

  function fecharConfirmacao() {
    setConfirmacao(null);
  }

  async function concluir(e) {
    e.preventDefault();

    setErro('');
    setMensagem('');

    if (!encontro) {
      setErro('Não existe um encontro disponível para inscrição.');
      return;
    }

    if (!pessoa && !novo) {
      setErro('Consulte seu CPF primeiro.');
      return;
    }

    if (tipo === 'Casal' && !conjuge && !novoConjuge) {
      setErro('Consulte o CPF do cônjuge.');
      return;
    }

    if (!equipeId) {
      setErro('Selecione sua equipe de preferência.');
      return;
    }

    setSalvando(true);

    try {
      const titular = await salvarPessoa(dados, pessoa, cpf);

      let vinculoId = null;
      let nomeParticipantes = titular.nome_completo;

      if (tipo === 'Casal') {
        const parceiro = await salvarPessoa(
          dadosConjuge,
          conjuge,
          cpfConjuge
        );

        nomeParticipantes =
          `${titular.nome_completo} e ${parceiro.nome_completo}`;

        let rel = vinculo;

        if (!rel) {
          const feminina = titular.sexo
            .toLowerCase()
            .startsWith('f')
            ? titular
            : parceiro;

          const masculina = titular.sexo
            .toLowerCase()
            .startsWith('m')
            ? titular
            : parceiro;

          if (
            !feminina ||
            !masculina ||
            feminina.id === masculina.id
          ) {
            throw new Error(
              'Confira o sexo informado para as duas pessoas.'
            );
          }

          const { data } = await api.post(
            '/vinculos-conjugais',
            {
              pessoa_feminina_id: feminina.id,
              pessoa_masculina_id: masculina.id
            }
          );

          rel = data;
        }

        vinculoId = rel.id;
      }

      const equipeEscolhida = opcoesEquipe.find(
        item => Number(item.id) === Number(equipeId)
      );

      await api.post('/inscricoes/', {
        encontro_id: Number(encontro.id),
        equipe_encontro_id: Number(equipeId),
        tipo_participacao: tipo,
        pessoa_id: tipo === 'Individual' ? titular.id : null,
        vinculo_conjugal_id: tipo === 'Casal' ? vinculoId : null
      });

      setConfirmacao({
        encontro: `${encontro.nome} · ${encontro.ano}`,
        participantes: nomeParticipantes,
        equipe: equipeEscolhida?.nome_no_encontro || 'Equipe selecionada'
      });

      setPessoa(null);
      setNovo(false);
      setConjuge(null);
      setNovoConjuge(false);
      setVinculo(null);

      setCpf('');
      setCpfConjuge('');
      setDados(pessoaVazia);
      setDadosConjuge(pessoaVazia);
      setEquipeId('');
      setTipo('Individual');
      setMensagem('');

    } catch (e) {
      setErro(mensagemErro(e));
    } finally {
      setSalvando(false);
    }
  }

  return (
    <section className="public-page">

      <ModalConfirmacao
        dados={confirmacao}
        fechar={fecharConfirmacao}
      />

      <div className="hero">
        <span className="eyebrow">INSCRIÇÕES</span>

        <h1>Tema da edição do encontro.</h1>

        <p>
          Preencha seus dados para participar do próximo
          Encontro de Casais.
        </p>

        {encontro && (
          <div className="event-pill">
            {encontro.nome} · {encontro.ano}
          </div>
        )}
      </div>

      {!encontro ? (
        <div className="notice">
          <strong>
            {erroEncontro || 'Inscrições indisponíveis no momento.'}
          </strong>

          <p>
            Não há encontro disponível para inscrição.
            Entre em contato com a organização.
          </p>
        </div>
      ) : (
        <form className="panel registration" onSubmit={concluir}>

          <div className="section-heading">
            <span className="step">1</span>
            <div>
              <h2>Seus dados</h2>
              <p>
                Informe seu CPF para localizar seu cadastro.
              </p>
            </div>
          </div>

          <div className="lookup-row">
            <label className="field grow">
              CPF
              <input
                inputMode="numeric"
                placeholder="000.000.000-00"
                value={formatarCpf(cpf)}
                onChange={e => {
                  setCpf(somenteNumeros(e.target.value));
                  setPessoa(null);
                  setNovo(false);
                  setMensagem('');
                  setErro('');
                  limparDadosConjuge();
                }}
                maxLength={14}
              />
            </label>

            <button
              type="button"
              className="button secondary lookup-button"
              onClick={consultarPessoa}
              disabled={buscando}
            >
              <Search size={17} />
              Consultar
            </button>
          </div>

          {pessoa && (
            <div className="person-found">
              <CheckCircle2 />
              Cadastro localizado:
              <strong>{pessoa.nome_completo}</strong>
            </div>
          )}

          {novo && (
            <>
              <p className="helper">
                Ainda não encontramos esse CPF.
                Faça seu cadastro abaixo.
              </p>

              <CampoPessoa
                dados={dados}
                setDados={setDados}
              />
            </>
          )}

          {pessoa && (
            <div className="person-summary">
              <strong>{pessoa.nome_completo}</strong>
              <span>
                {pessoa.celular} · {pessoa.profissao}
              </span>

              <button
                type="button"
                className="text-button"
                onClick={() => {
                  setNovo(true);
                  setDados(pessoa);
                }}
              >
                Conferir/editar dados
              </button>
            </div>
          )}

          <div className="divider" />

          <div className="section-heading">
            <span className="step">2</span>
            <div>
              <h2>Tipo de participação</h2>
              <p>
                Você pode se inscrever individualmente
                ou com seu cônjuge.
              </p>
            </div>
          </div>

          <div className="choice-grid">
            <button
              type="button"
              className={
                tipo === 'Individual'
                  ? 'choice selected'
                  : 'choice'
              }
              onClick={() => setTipo('Individual')}
            >
              <UserRound />
              <strong>Individual</strong>
              <small>Somente minha inscrição</small>
            </button>

            <button
              type="button"
              className={
                tipo === 'Casal'
                  ? 'choice selected'
                  : 'choice'
              }
              onClick={() => setTipo('Casal')}
            >
              <HeartHandshake />
              <strong>Casal</strong>
              <small>Inscrição do casal</small>
            </button>
          </div>

          {tipo === 'Casal' && (
            <div className="spouse-box">
              <div className="section-heading">
                <Users />
                <div>
                  <h3>Dados do cônjuge</h3>
                  <p>
                    Informe o CPF para localizar ou cadastrar.
                  </p>
                </div>
              </div>

              <div className="lookup-row">
                <label className="field grow">
                  CPF do cônjuge
                  <input
                    inputMode="numeric"
                    placeholder="000.000.000-00"
                    value={formatarCpf(cpfConjuge)}
                    onChange={e => {
                      setCpfConjuge(
                        somenteNumeros(e.target.value)
                      );
                      setConjuge(null);
                      setNovoConjuge(false);
                      setVinculo(null);
                    }}
                    maxLength={14}
                  />
                </label>

                <button
                  type="button"
                  className="button secondary lookup-button"
                  onClick={consultarConjuge}
                  disabled={buscando}
                >
                  <Search size={17} />
                  Consultar
                </button>
              </div>

              {conjuge && (
                <div className="person-found">
                  <CheckCircle2 />
                  Cadastro localizado:
                  <strong>{conjuge.nome_completo}</strong>
                  {vinculo && (
                    <span> · vínculo conjugal ativo</span>
                  )}
                </div>
              )}

              {novoConjuge && (
                <>
                  <p className="helper">
                    Preencha os dados do cônjuge para cadastrá-lo.
                  </p>

                  <CampoPessoa
                    dados={dadosConjuge}
                    setDados={setDadosConjuge}
                  />
                </>
              )}

              {conjuge && (
                <div className="person-summary">
                  <strong>{conjuge.nome_completo}</strong>
                  <span>
                    {conjuge.celular} · {conjuge.profissao}
                  </span>

                  <button
                    type="button"
                    className="text-button"
                    onClick={() => {
                      setNovoConjuge(true);
                      setDadosConjuge(conjuge);
                    }}
                  >
                    Conferir/editar dados
                  </button>
                </div>
              )}
            </div>
          )}

          <div className="divider" />

          <div className="section-heading">
            <span className="step">3</span>
            <div>
              <h2>Equipe de preferência</h2>
              <p>
                Escolha a equipe em que deseja participar.
              </p>
            </div>
          </div>

          <label className="field">
            Equipe
            <select
              required
              value={equipeId}
              onChange={e => setEquipeId(e.target.value)}
            >
              <option value="">Selecione sua equipe</option>

              {opcoesEquipe.map(item => (
                <option
                  key={item.id}
                  value={item.id}
                >
                  {item.nome_no_encontro}
                </option>
              ))}
            </select>
          </label>

          {erro && (
            <div className="alert error">{erro}</div>
          )}

          {mensagem && (
            <div className="alert success">{mensagem}</div>
          )}

          <button
            className="button primary submit-button"
            type="submit"
            disabled={salvando || buscando}
          >
            {salvando
              ? 'Enviando inscrição...'
              : 'Confirmar inscrição'}
          </button>

          <p className="privacy-note">
            Confira os dados antes de enviar.
            Em caso de dúvida, procure a organização do encontro.
          </p>

        </form>
      )}
    </section>
  );
}


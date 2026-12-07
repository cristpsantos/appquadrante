export const somenteNumeros = (valor = '') => String(valor).replace(/\D/g, '');
export const formatarCpf = (valor = '') => somenteNumeros(valor)
  .slice(0, 11).replace(/(\d{3})(\d)/, '$1.$2')
  .replace(/(\d{3})(\d)/, '$1.$2').replace(/(\d{3})(\d{1,2})$/, '$1-$2');

export function dataHoje() {
  const agora = new Date();
  const local = new Date(agora.getTime() - agora.getTimezoneOffset() * 60000);
  return local.toISOString().slice(0, 10);
}

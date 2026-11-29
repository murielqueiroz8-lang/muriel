// Servidor de mensagem automática do WhatsApp (API Cloud da Meta).
// Sem dependências: requer apenas Node 18 ou superior.
const http = require('http');

const cfg = {
  porta: Number(process.env.PORT || 3000),
  token: process.env.WHATSAPP_TOKEN || '',            // token de acesso da Meta
  idNumero: process.env.WHATSAPP_PHONE_NUMBER_ID || '', // ID do número (não é o telefone)
  verifyToken: process.env.WEBHOOK_VERIFY_TOKEN || '',  // texto que você define na Meta
  segredo: process.env.CHAMADA_SECRET || '',            // protege /chamada-perdida
  versao: process.env.GRAPH_VERSION || 'v21.0',
  template: process.env.TEMPLATE_NAME || '',            // modelo aprovado (fora das 24h)
  idioma: process.env.TEMPLATE_LANG || 'pt_BR',
  mensagem: process.env.MENSAGEM_AUTOMATICA ||
    'Olá! Não conseguimos atender sua ligação agora. Responda esta mensagem com o que você precisa e retornaremos em breve.',
  cooldownMin: Number(process.env.COOLDOWN_MINUTOS || 60), // evita mensagens repetidas
};

const ultimoEnvio = new Map(); // numero -> timestamp

function numeroValido(n) {
  return typeof n === 'string' && /^\d{10,15}$/.test(n);
}

async function enviar(numero) {
  const agora = Date.now();
  const anterior = ultimoEnvio.get(numero) || 0;
  if (agora - anterior < cfg.cooldownMin * 60000) return { ignorado: 'cooldown' };
  if (!cfg.idNumero) throw new Error('WHATSAPP_PHONE_NUMBER_ID não configurado');

  const corpo = cfg.template
    ? { messaging_product: 'whatsapp', to: numero, type: 'template',
        template: { name: cfg.template, language: { code: cfg.idioma } } }
    : { messaging_product: 'whatsapp', to: numero, type: 'text',
        text: { body: cfg.mensagem } };

  const headers = { 'Content-Type': 'application/json' };
  if (cfg.token) headers.Authorization = 'Bearer ' + cfg.token;

  const r = await fetch(`https://graph.facebook.com/${cfg.versao}/${cfg.idNumero}/messages`, {
    method: 'POST', headers, body: JSON.stringify(corpo),
  });
  const dados = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error('Meta respondeu ' + r.status + ': ' + JSON.stringify(dados));
  ultimoEnvio.set(numero, agora);
  return { enviado: true };
}

function lerCorpo(req) {
  return new Promise((ok, erro) => {
    let txt = '';
    req.on('data', (c) => { txt += c; if (txt.length > 1e6) { req.destroy(); erro(new Error('corpo grande')); } });
    req.on('end', () => { try { ok(txt ? JSON.parse(txt) : {}); } catch (e) { erro(e); } });
    req.on('error', erro);
  });
}

function responder(res, status, obj) {
  res.writeHead(status, { 'Content-Type': 'application/json; charset=utf-8' });
  res.end(typeof obj === 'string' ? obj : JSON.stringify(obj));
}

const servidor = http.createServer(async (req, res) => {
  const url = new URL(req.url, 'http://localhost');
  try {
    // Verificação do webhook pela Meta
    if (req.method === 'GET' && url.pathname === '/webhook') {
      const ok = cfg.verifyToken &&
        url.searchParams.get('hub.mode') === 'subscribe' &&
        url.searchParams.get('hub.verify_token') === cfg.verifyToken;
      return ok ? responder(res, 200, url.searchParams.get('hub.challenge') || '') : responder(res, 403, { erro: 'token inválido' });
    }

    // Mensagem recebida no WhatsApp -> resposta automática
    if (req.method === 'POST' && url.pathname === '/webhook') {
      const corpo = await lerCorpo(req);
      responder(res, 200, { ok: true }); // a Meta exige resposta rápida
      const numeros = new Set();
      for (const e of corpo.entry || [])
        for (const c of e.changes || [])
          for (const m of (c.value && c.value.messages) || [])
            if (numeroValido(m.from)) numeros.add(m.from);
      for (const n of numeros) {
        enviar(n).then((r) => console.log('resposta automática', n.slice(-4), r))
                 .catch((e) => console.error('falha', e.message));
      }
      return;
    }

    // Chamada perdida (acionado por sua central, Twilio, Make, Zapier etc.)
    if (req.method === 'POST' && url.pathname === '/chamada-perdida') {
      if (!cfg.segredo || req.headers['x-secret'] !== cfg.segredo) return responder(res, 401, { erro: 'não autorizado' });
      const { numero } = await lerCorpo(req);
      const limpo = String(numero || '').replace(/\D/g, '');
      if (!numeroValido(limpo)) return responder(res, 400, { erro: 'numero inválido (use DDI+DDD+número, só dígitos)' });
      return responder(res, 200, await enviar(limpo));
    }

    responder(res, 404, { erro: 'rota não encontrada' });
  } catch (e) {
    console.error(e.message);
    if (!res.headersSent) responder(res, 500, { erro: e.message });
  }
});

if (require.main === module) {
  servidor.listen(cfg.porta, () => console.log('Servidor na porta ' + cfg.porta));
}
module.exports = { servidor, numeroValido };

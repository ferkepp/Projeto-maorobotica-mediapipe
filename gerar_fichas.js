/* Gera 3 fichas "TERMO DE COMPARECIMENTO A MENTORIA" preenchidas com o
   conteudo real do projeto, seguindo o modelo da UNIFASIPE. */
const fs = require("fs");
const D = require("C:/Users/USER/AppData/Roaming/npm/node_modules/docx");
const {
  Document, Packer, Paragraph, TextRun, AlignmentType, LineRuleType
} = D;

const FONT = "Arial";
const OUTDIR = "C:/Users/USER/Downloads";

const ALUNO   = "Joshua Borsatto";
const MENTOR  = "William Hubner";
const PROJETO = "Mão Robótica Controlada por Visão Computacional com MediaPipe";

// ---- Conteudo real de cada encontro (baseado no cronograma do projeto) ----
const FICHAS = [
  {
    hora: "14:30", dia: "13", mes: "03", ano: "2026",
    mesExt: "março",
    obs: [
      "Apresentação da proposta do projeto e definição do escopo e dos objetivos geral e específicos.",
      "Levantamento dos requisitos funcionais e não funcionais e definição da arquitetura do sistema em quatro camadas: aquisição, processamento, comunicação e atuação.",
      "Escolha das tecnologias a serem utilizadas (Python, MediaPipe, OpenCV, PyFirmata e Arduino UNO) e do cronograma de desenvolvimento.",
      "Orientações do mentor quanto à delimitação do escopo e à viabilidade técnica do protótipo.",
    ],
  },
  {
    hora: "15:00", dia: "17", mes: "04", ano: "2026",
    mesExt: "abril",
    obs: [
      "Acompanhamento da montagem do hardware: Arduino UNO, cinco servomotores SG90, fonte externa de 5 V e estrutura da mão impressa em 3D.",
      "Discussão do esquema de ligação eletrônica, do mapeamento dos pinos D6 a D10 e da necessidade de terra (GND) comum entre a fonte e o Arduino.",
      "Integração do MediaPipe Hands (detecção dos 21 landmarks) e implementação da lógica de mapeamento dedos–servos via protocolo Firmata.",
      "Orientações sobre alimentação externa dos servos e organização do código em módulos.",
    ],
  },
  {
    hora: "14:00", dia: "22", mes: "05", ano: "2026",
    mesExt: "maio",
    obs: [
      "Revisão da rotina de calibração dos servomotores e dos limites de mão aberta e fechada de cada dedo.",
      "Correção do problema de giro descontrolado dos servos, com implementação de limites de segurança (clamp de ângulos), histerese na detecção e autodetecção da porta serial.",
      "Desenvolvimento da interface de visão computacional para apresentação em feira e revisão da documentação acadêmica conforme as normas ABNT.",
      "Orientações sobre robustez do sistema e preparação para a apresentação pública do projeto.",
    ],
  },
];

function t(text, o = {}) {
  return new TextRun({ text, font: FONT, size: o.size || 24, bold: o.bold, italics: o.italics });
}
function pc(runs, o = {}) {                       // paragrafo centralizado
  return new Paragraph({ alignment: AlignmentType.CENTER,
    spacing: { after: o.after != null ? o.after : 0, line: 276, lineRule: LineRuleType.AUTO },
    children: Array.isArray(runs) ? runs : [t(runs, o)] });
}
function pj(runs, o = {}) {                        // paragrafo justificado
  return new Paragraph({ alignment: AlignmentType.JUSTIFIED,
    spacing: { after: o.after != null ? o.after : 0, line: 360, lineRule: LineRuleType.AUTO },
    children: runs });
}
function vazio(n = 1) {
  return Array.from({ length: n }, () => new Paragraph({ children: [t("")] }));
}

function montaFicha(f) {
  return [
    pc([t("CENTRO UNIVERSITÁRIO UNIFASIPE", { bold: true })]),
    pc([t("CURSO DE ANÁLISE E DESENVOLVIMENTO DE SISTEMAS", { bold: true })]),
    pc([t("CAMPUS JET - SINOP/MT", { bold: true })], { after: 360 }),

    pc([t("TERMO DE COMPARECIMENTO A MENTORIA", { bold: true })], { after: 360 }),

    pj([
      t("Eu, "), t(MENTOR, { bold: true }),
      t(", declaro que às "), t(f.hora, { bold: true }),
      t(" do dia "), t(`${f.dia}/${f.mes}/${f.ano}`, { bold: true }),
      t(" ocorreu a reunião de orientação do projeto: "),
      t(PROJETO, { bold: true }),
      t(" do(s) aluno(s) "), t(ALUNO, { bold: true }),
      t(" referente à matéria de projeto interdisciplinar "),
      t("4", { bold: true }), t("."),
    ], { after: 240 }),

    pj([t("Observações importantes:", { bold: true })], { after: 120 }),
    ...f.obs.map(o => new Paragraph({
      alignment: AlignmentType.JUSTIFIED,
      bullet: { level: 0 },
      spacing: { after: 80, line: 360, lineRule: LineRuleType.AUTO },
      children: [t(o)],
    })),

    ...vazio(2),
    pc([t("___________________________________________")], { after: 0 }),
    pc([t("Assinatura do(a) mentor(a)")], { after: 240 }),

    pc([t("_______________________________________________________________________")], { after: 0 }),
    pc([t("Assinatura do(s) aluno(s)")], { after: 360 }),

    pj([t(`Sinop, ${f.dia} de ${f.mesExt} de ${f.ano}.`)]),
  ];
}

FICHAS.forEach((f, i) => {
  const doc = new Document({
    styles: { default: { document: { run: { font: FONT, size: 24 } } } },
    sections: [{
      properties: { page: { size: { width: 11906, height: 16838 },   // A4
        margin: { top: 1440, right: 1440, bottom: 1440, left: 1440 } } },
      children: montaFicha(f),
    }],
  });
  const out = `${OUTDIR}/ficha_mentoria_${i + 1}.docx`;
  Packer.toBuffer(doc).then(buf => {
    fs.writeFileSync(out, buf);
    console.log("OK ->", out);
  });
});

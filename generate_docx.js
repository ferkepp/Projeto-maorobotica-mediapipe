/* ============================================================================
   Gerador da Documentacao Academica — "Mao Robotica Controlada por MediaPipe"
   Replica a formatacao do modelo UNIFASIPE e insere os 7 diagramas + logo.
   ============================================================================ */
const fs = require("fs");
const path = require("path");
const D = require("C:/Users/USER/AppData/Roaming/npm/node_modules/docx");
const {
  Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell, ImageRun,
  Header, Footer, AlignmentType, LevelFormat, TabStopType, TabStopPosition,
  TableOfContents, HeadingLevel, BorderStyle, WidthType, ShadingType,
  VerticalAlign, PageNumber, PageBreak, LineRuleType, convertInchesToTwip
} = D;

/* ----------------------------- caminhos ----------------------------------- */
const BASE = "C:/Users/USER/Desktop/Projeto braco robotica/mao-robotica-mediapipe";
const DIAG = path.join(BASE, "diagramas");
const LOGO = "C:/Users/USER/Desktop/Projeto braco robotica/modelo_unpacked/word/media/image1.jpeg";
const OUT  = path.join(BASE, "Documentacao_Mao_Robotica.docx");

/* ----------------------------- cores -------------------------------------- */
const AZUL = "1F4E79";
const CINZA = "595959";
const PRETO = "000000";

/* ----------------------------- medidas ------------------------------------ */
const CONTENT_TW = 10080;          // largura util em twips (12240 - 1080 - 1080)
const FONT = "Arial";

/* ===========================================================================
   HELPERS
   =========================================================================== */
// Paragrafo de corpo de texto (justificado, recuo 1a linha, 1,5 linha)
function corpo(runs, opts = {}) {
  return new Paragraph({
    alignment: AlignmentType.JUSTIFIED,
    spacing: { line: 360, lineRule: LineRuleType.AUTO, after: 120, ...(opts.spacing || {}) },
    indent: opts.noIndent ? undefined : { firstLine: 851 },
    children: Array.isArray(runs) ? runs : [new TextRun({ text: runs, size: 24, font: FONT })],
  });
}
function t(text, o = {}) { return new TextRun({ text, size: 24, font: FONT, ...o }); }

// Texto simples (paragrafo) sem recuo, opcionalmente centralizado
function p(text, o = {}) {
  return new Paragraph({
    alignment: o.align || AlignmentType.LEFT,
    spacing: { line: 360, lineRule: LineRuleType.AUTO, after: o.after != null ? o.after : 120, before: o.before || 0 },
    indent: o.indent,
    children: [new TextRun({ text, size: o.size || 24, font: FONT, bold: o.bold, italics: o.italics, color: o.color, allCaps: o.caps })],
  });
}
function vazio(n = 1) { return Array.from({ length: n }, () => new Paragraph({ children: [new TextRun({ text: "", font: FONT, size: 24 })] })); }

// Titulos numerados (usam estilos Heading1/2/3 sobrescritos -> entram no Sumario)
function h1(text) {
  return new Paragraph({ heading: HeadingLevel.HEADING_1, spacing: { before: 360, after: 200, line: 360, lineRule: LineRuleType.AUTO },
    children: [new TextRun({ text, bold: true, allCaps: true, size: 24, font: FONT, color: AZUL })] });
}
function h2(text) {
  return new Paragraph({ heading: HeadingLevel.HEADING_2, spacing: { before: 280, after: 160, line: 360, lineRule: LineRuleType.AUTO },
    children: [new TextRun({ text, bold: true, size: 24, font: FONT, color: AZUL })] });
}
function h3(text) {
  return new Paragraph({ heading: HeadingLevel.HEADING_3, spacing: { before: 220, after: 140, line: 360, lineRule: LineRuleType.AUTO },
    children: [new TextRun({ text, bold: true, italics: true, size: 24, font: FONT, color: CINZA })] });
}
// Titulo pre-textual (NAO entra no Sumario, conforme ABNT) - usa estilo proprio
function hSemNum(text) {
  return new Paragraph({ style: "TituloPre", alignment: AlignmentType.CENTER,
    spacing: { before: 200, after: 240, line: 360, lineRule: LineRuleType.AUTO },
    children: [new TextRun({ text, bold: true, allCaps: true, size: 24, font: FONT, color: AZUL })] });
}

// Figura: imagem centralizada + legenda + fonte
function figura(file, wpx, hpx, num, titulo, fonte) {
  const data = fs.readFileSync(path.join(DIAG, file));
  return [
    new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 200, after: 60 }, keepNext: true, keepLines: true,
      children: [new ImageRun({ type: "png", data, transformation: { width: wpx, height: hpx },
        altText: { title: titulo, description: titulo, name: file } })] }),
    new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 0, after: 0 }, keepNext: true, keepLines: true,
      children: [new TextRun({ text: `Figura ${num} – ${titulo}`, size: 20, font: FONT, bold: true, color: CINZA })] }),
    new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 0, after: 200 }, keepLines: true,
      children: [new TextRun({ text: `Fonte: ${fonte}`, size: 20, font: FONT, color: CINZA })] }),
  ];
}

// Legenda de quadro (acima da tabela)
function quadroTitulo(num, titulo) {
  return new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 200, after: 60 },
    children: [new TextRun({ text: `Quadro ${num} – ${titulo}`, size: 20, font: FONT, bold: true, color: CINZA })] });
}
function fonteQuadro(fonte) {
  return new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 40, after: 200 },
    children: [new TextRun({ text: `Fonte: ${fonte}`, size: 20, font: FONT, color: CINZA })] });
}

// Celula de tabela
function cell(content, o = {}) {
  const runs = Array.isArray(content) ? content
    : [new TextRun({ text: String(content), size: o.size || 22, font: FONT, bold: o.bold, color: o.color })];
  return new TableCell({
    width: { size: o.w, type: WidthType.DXA },
    shading: o.fill ? { fill: o.fill, type: ShadingType.CLEAR, color: "auto" } : undefined,
    verticalAlign: VerticalAlign.CENTER,
    margins: { top: 60, bottom: 60, left: 110, right: 110 },
    children: [new Paragraph({ alignment: o.align || AlignmentType.LEFT,
      spacing: { line: 276, lineRule: LineRuleType.AUTO, after: 0 }, children: runs })],
  });
}
const BRD = { style: BorderStyle.SINGLE, size: 4, color: "AAB7C4" };
function tabela(widths, rows) {
  return new Table({
    width: { size: CONTENT_TW, type: WidthType.DXA },
    columnWidths: widths,
    borders: { top: BRD, bottom: BRD, left: BRD, right: BRD, insideHorizontal: BRD, insideVertical: BRD },
    rows,
  });
}
function headerRow(labels, widths) {
  return new TableRow({ tableHeader: true, children: labels.map((l, i) =>
    cell([new TextRun({ text: l, size: 22, font: FONT, bold: true, color: "FFFFFF" })],
      { w: widths[i], fill: AZUL, align: AlignmentType.CENTER })) });
}

/* ===========================================================================
   PRE-TEXTUAIS
   =========================================================================== */
const ANO = "2026";
const CIDADE = "Sinop – MT";
const ALUNO = "JOSHUA BORSATTO";
const TITULO = "MÃO ROBÓTICA CONTROLADA POR VISÃO COMPUTACIONAL COM MEDIAPIPE";
const SUBTITULO = "Sistema de teleoperação em tempo real de uma mão impressa em 3D a partir do rastreamento de mãos por webcam";
const CURSO = "CURSO DE ANÁLISE E DESENVOLVIMENTO DE SISTEMAS";

const logoData = fs.readFileSync(LOGO);
function logoPar(w = 300) {
  return new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 120 },
    children: [new ImageRun({ type: "jpg", data: logoData, transformation: { width: w, height: Math.round(w * 101 / 343) },
      altText: { title: "Logo", description: "Logotipo da instituicao", name: "logo" } })] });
}

const capa = [
  logoPar(320),
  p("CENTRO UNIVERSITÁRIO FASIPE – UNIFASIPE", { align: AlignmentType.CENTER, bold: true, size: 24, after: 40 }),
  p(CURSO, { align: AlignmentType.CENTER, bold: true, size: 24, after: 40 }),
  p("PROJETO INTERDISCIPLINAR", { align: AlignmentType.CENTER, size: 22, color: CINZA, after: 0 }),
  ...vazio(6),
  p(ALUNO, { align: AlignmentType.CENTER, bold: true, size: 24, after: 0 }),
  ...vazio(4),
  p(TITULO, { align: AlignmentType.CENTER, bold: true, size: 30, after: 80 }),
  p(SUBTITULO, { align: AlignmentType.CENTER, italics: true, size: 22, color: CINZA, after: 0 }),
  ...vazio(10),
  p(CIDADE, { align: AlignmentType.CENTER, bold: true, size: 24, after: 0 }),
  p(ANO, { align: AlignmentType.CENTER, bold: true, size: 24, after: 0 }),
];

const folhaRosto = [
  p(ALUNO, { align: AlignmentType.CENTER, bold: true, size: 24, before: 200, after: 0 }),
  ...vazio(8),
  p(TITULO, { align: AlignmentType.CENTER, bold: true, size: 28, after: 80 }),
  p(SUBTITULO, { align: AlignmentType.CENTER, italics: true, size: 22, color: CINZA, after: 0 }),
  ...vazio(3),
  new Paragraph({ alignment: AlignmentType.JUSTIFIED, indent: { left: 4252 },
    spacing: { line: 276, lineRule: LineRuleType.AUTO, after: 0 },
    children: [new TextRun({ size: 22, font: FONT, text:
      "Trabalho de Projeto Interdisciplinar apresentado ao Curso de Análise e Desenvolvimento de Sistemas do Centro Universitário Fasipe – UNIFASIPE, como requisito parcial para a obtenção de avaliação nas disciplinas do semestre." })] }),
  ...vazio(2),
  new Paragraph({ alignment: AlignmentType.JUSTIFIED, indent: { left: 4252 },
    spacing: { line: 276, lineRule: LineRuleType.AUTO, after: 0 },
    children: [new TextRun({ size: 22, font: FONT, text: "Orientador(a): Prof.(a) ______________________________" })] }),
  ...vazio(10),
  p(CIDADE, { align: AlignmentType.CENTER, bold: true, size: 24, after: 0 }),
  p(ANO, { align: AlignmentType.CENTER, bold: true, size: 24, after: 0 }),
];

const dedicatoria = [
  ...vazio(12),
  new Paragraph({ alignment: AlignmentType.JUSTIFIED, indent: { left: 4252 },
    spacing: { line: 360, lineRule: LineRuleType.AUTO },
    children: [new TextRun({ italics: true, size: 24, font: FONT, text:
      "Dedico este trabalho a todos que enxergam na tecnologia uma ferramenta de inclusão e de transformação social, e à minha família, que sempre incentivou a minha curiosidade e a minha vontade de construir." })] }),
];

const agradecimentos = [
  hSemNum("Agradecimentos"),
  corpo("Agradeço, primeiramente, aos professores do Curso de Análise e Desenvolvimento de Sistemas do Centro Universitário Fasipe, cuja dedicação e orientação foram fundamentais para o amadurecimento técnico e científico necessário à realização deste projeto."),
  corpo("Agradeço à minha família, pelo apoio incondicional e pela compreensão nos momentos de dedicação intensa ao desenvolvimento e à documentação deste sistema."),
  corpo("Estendo meus agradecimentos à comunidade de software livre – em especial aos mantenedores das bibliotecas MediaPipe, OpenCV e PyFirmata e da plataforma Arduino – cujo trabalho colaborativo tornou possível a construção de uma solução de baixo custo e alto valor educacional."),
];

const epigrafe = [
  ...vazio(14),
  new Paragraph({ alignment: AlignmentType.JUSTIFIED, indent: { left: 4252 },
    spacing: { line: 360, lineRule: LineRuleType.AUTO },
    children: [new TextRun({ italics: true, size: 24, font: FONT, text:
      "“Qualquer tecnologia suficientemente avançada é indistinguível de magia.”" })] }),
  new Paragraph({ alignment: AlignmentType.RIGHT, indent: { left: 4252 },
    spacing: { line: 360, lineRule: LineRuleType.AUTO },
    children: [new TextRun({ italics: true, size: 22, font: FONT, color: CINZA, text: "Arthur C. Clarke" })] }),
];

const resumo = [
  hSemNum("Resumo"),
  new Paragraph({ alignment: AlignmentType.JUSTIFIED, spacing: { line: 360, lineRule: LineRuleType.AUTO, after: 120 },
    children: [new TextRun({ size: 24, font: FONT, text:
      "Este trabalho apresenta o desenvolvimento de uma mão robótica impressa em 3D controlada em tempo real por visão computacional. O sistema captura a imagem da mão do usuário por meio de uma webcam, identifica 21 pontos de referência (landmarks) com a biblioteca MediaPipe Hands e calcula o grau de flexão de cada dedo. Esses valores são convertidos em ângulos e enviados, via PyFirmata, a um microcontrolador Arduino UNO que aciona cinco servomotores SG90 responsáveis por movimentar os dedos da prótese robótica, de modo que ela espelhe os gestos humanos. A solução foi construída integralmente com ferramentas de código aberto e componentes de baixo custo, com foco em aplicações educacionais e em estudos de interface humano-máquina. O processo de calibração, que associa as posições de mão aberta e fechada aos limites mecânicos de cada servo, mostrou-se determinante para a fidelidade do movimento. Os resultados demonstram que é possível obter teleoperação fluida, com latência perceptível baixa, utilizando apenas uma webcam comum, validando o uso de visão computacional como interface natural de controle robótico." })] }),
  new Paragraph({ alignment: AlignmentType.JUSTIFIED, spacing: { line: 360, lineRule: LineRuleType.AUTO, before: 120 },
    children: [new TextRun({ bold: true, size: 24, font: FONT, text: "Palavras-chave: " }),
      new TextRun({ size: 24, font: FONT, text: "Visão Computacional. Robótica. MediaPipe. Arduino. Impressão 3D. Interface Humano-Máquina." })] }),
];

const abstract = [
  hSemNum("Abstract"),
  new Paragraph({ alignment: AlignmentType.JUSTIFIED, spacing: { line: 360, lineRule: LineRuleType.AUTO, after: 120 },
    children: [new TextRun({ italics: true, size: 24, font: FONT, text:
      "This work presents the development of a 3D-printed robotic hand controlled in real time by computer vision. The system captures the user’s hand image through a webcam, identifies 21 reference points (landmarks) using the MediaPipe Hands library, and computes the flexion of each finger. These values are converted into angles and sent, through PyFirmata, to an Arduino UNO microcontroller that drives five SG90 servo motors responsible for moving the fingers of the robotic prosthesis so that it mirrors human gestures. The solution was entirely built with open-source tools and low-cost components, focusing on educational applications and human-machine interface studies. The calibration process, which maps the open and closed hand positions to the mechanical limits of each servo, proved decisive for movement fidelity. The results show that fluid teleoperation with low perceived latency can be achieved using only a common webcam, validating computer vision as a natural robotic control interface." })] }),
  new Paragraph({ alignment: AlignmentType.JUSTIFIED, spacing: { line: 360, lineRule: LineRuleType.AUTO, before: 120 },
    children: [new TextRun({ bold: true, italics: true, size: 24, font: FONT, text: "Keywords: " }),
      new TextRun({ italics: true, size: 24, font: FONT, text: "Computer Vision. Robotics. MediaPipe. Arduino. 3D Printing. Human-Machine Interface." })] }),
];

/* ---- Lista de Figuras ---- */
const figuras = [
  ["1", "Arquitetura geral do sistema"],
  ["2", "Esquema de ligação eletrônica entre Arduino e servomotores"],
  ["3", "Os 21 landmarks da mão detectados pelo MediaPipe"],
  ["4", "Diagrama de casos de uso do sistema"],
  ["5", "Fluxograma do laço principal de execução"],
  ["6", "Fluxograma do processo de calibração"],
  ["7", "Curva de mapeamento da calibração dos servomotores"],
  ["8", "Modelo virtual do circuito montado no Tinkercad"],
];
function listaLeader(rotulo, pag) {
  return new Paragraph({
    spacing: { line: 340, lineRule: LineRuleType.AUTO, after: 40 },
    tabStops: [{ type: TabStopType.RIGHT, position: CONTENT_TW, leader: "dot" }],
    children: [new TextRun({ size: 24, font: FONT, text: `${rotulo}\t${pag != null ? pag : ""}` })],
  });
}
// Paginas reais (extraidas do PDF gerado pelo Word) onde cada figura/quadro aparece
const figPages = { 1: 18, 2: 20, 3: 22, 4: 23, 5: 24, 6: 25, 7: 26, 8: 21 };
const quadroPages = { 1: 18, 2: 20, 3: 25, 4: 27, 5: 28, 6: 28, 7: 29 };
const listaFiguras = [
  hSemNum("Lista de Figuras"),
  ...figuras.map(([n, ti]) => listaLeader(`Figura ${n} – ${ti}`, figPages[n])),
];

/* ---- Lista de Quadros ---- */
const quadros = [
  ["1", "Componentes de hardware utilizados"],
  ["2", "Mapeamento entre pinos do Arduino, servos e dedos"],
  ["3", "Ângulos de calibração dos servomotores"],
  ["4", "Requisitos funcionais e não funcionais"],
  ["5", "Cronograma de desenvolvimento"],
  ["6", "Análise de riscos do projeto"],
  ["7", "Medidas de segurança implementadas no controle dos servomotores"],
];
const listaQuadros = [
  hSemNum("Lista de Quadros"),
  ...quadros.map(([n, ti]) => listaLeader(`Quadro ${n} – ${ti}`, quadroPages[n])),
];

/* ---- Lista de Siglas ---- */
const siglas = [
  ["ABNT", "Associação Brasileira de Normas Técnicas"],
  ["ADS", "Análise e Desenvolvimento de Sistemas"],
  ["API", "Application Programming Interface (Interface de Programação de Aplicações)"],
  ["CV", "Computer Vision (Visão Computacional)"],
  ["FPS", "Frames Per Second (Quadros por Segundo)"],
  ["GND", "Ground (Terra / referência elétrica)"],
  ["IDE", "Integrated Development Environment (Ambiente de Desenvolvimento Integrado)"],
  ["LED", "Light Emitting Diode (Diodo Emissor de Luz)"],
  ["ML", "Machine Learning (Aprendizado de Máquina)"],
  ["PLA", "Ácido Polilático (filamento para impressão 3D)"],
  ["PWM", "Pulse Width Modulation (Modulação por Largura de Pulso)"],
  ["USB", "Universal Serial Bus"],
];
const listaSiglas = [
  hSemNum("Lista de Siglas e Abreviaturas"),
  ...siglas.map(([s, d]) => new Paragraph({
    spacing: { line: 312, lineRule: LineRuleType.AUTO, after: 40 },
    tabStops: [{ type: TabStopType.LEFT, position: 1400 }],
    children: [new TextRun({ bold: true, size: 24, font: FONT, text: s }),
      new TextRun({ size: 24, font: FONT, text: `\t${d}` })] })),
];

/* ---- Historico de revisao ---- */
const histRev = [
  hSemNum("Histórico da Revisão"),
  tabela([1500, 1800, 5180, 1600], [
    headerRow(["Versão", "Data", "Descrição", "Autor"], [1500, 1800, 5180, 1600]),
    new TableRow({ children: [
      cell("1.0", { w: 1500, align: AlignmentType.CENTER }),
      cell("10/03/2026", { w: 1800, align: AlignmentType.CENTER }),
      cell("Estrutura inicial do documento e levantamento de requisitos.", { w: 5180 }),
      cell("J. Borsatto", { w: 1600, align: AlignmentType.CENTER }) ] }),
    new TableRow({ children: [
      cell("1.1", { w: 1500, align: AlignmentType.CENTER }),
      cell("02/04/2026", { w: 1800, align: AlignmentType.CENTER }),
      cell("Montagem do hardware, esquema de ligação e primeiros testes de servo.", { w: 5180 }),
      cell("J. Borsatto", { w: 1600, align: AlignmentType.CENTER }) ] }),
    new TableRow({ children: [
      cell("1.2", { w: 1500, align: AlignmentType.CENTER }),
      cell("28/04/2026", { w: 1800, align: AlignmentType.CENTER }),
      cell("Integração do MediaPipe, mapeamento de dedos e rotina de calibração.", { w: 5180 }),
      cell("J. Borsatto", { w: 1600, align: AlignmentType.CENTER }) ] }),
    new TableRow({ children: [
      cell("2.0", { w: 1500, align: AlignmentType.CENTER }),
      cell("29/05/2026", { w: 1800, align: AlignmentType.CENTER }),
      cell("Versão final: resultados, diagramas, ajustes de texto e formatação ABNT.", { w: 5180 }),
      cell("J. Borsatto", { w: 1600, align: AlignmentType.CENTER }) ] }),
    new TableRow({ children: [
      cell("2.1", { w: 1500, align: AlignmentType.CENTER }),
      cell("09/06/2026", { w: 1800, align: AlignmentType.CENTER }),
      cell("Inclusão das medidas de segurança no acionamento dos servomotores e dos ajustes de robustez para apresentação.", { w: 5180 }),
      cell("J. Borsatto", { w: 1600, align: AlignmentType.CENTER }) ] }),
  ]),
  fonteQuadro("o autor (2026)."),
];

/* ---- Sumario ---- */
const sumario = [
  hSemNum("Sumário"),
  new TableOfContents("Sumário", { hyperlink: true, headingStyleRange: "1-3", captionLabel: undefined }),
];

/* ===========================================================================
   CORPO DO TRABALHO
   =========================================================================== */
const corpoDoc = [];
function push(...x) { x.forEach(e => Array.isArray(e) ? corpoDoc.push(...e) : corpoDoc.push(e)); }

/* ---------- 1 INTRODUCAO ---------- */
push(new Paragraph({ pageBreakBefore: true, heading: HeadingLevel.HEADING_1,
  spacing: { before: 0, after: 200, line: 360, lineRule: LineRuleType.AUTO },
  children: [new TextRun({ text: "1 INTRODUÇÃO", bold: true, allCaps: true, size: 24, font: FONT, color: AZUL })] }));
push(corpo("A interação entre seres humanos e máquinas tem evoluído de comandos manuais e periféricos físicos para formas cada vez mais naturais de comunicação, nas quais gestos, voz e movimento corporal passam a ser interpretados diretamente pelo computador. Nesse cenário, a visão computacional consolidou-se como uma das tecnologias mais promissoras, pois permite que uma simples câmera funcione como sensor capaz de compreender a intenção do usuário. O presente trabalho insere-se nesse contexto ao propor uma mão robótica capaz de reproduzir, em tempo real, os movimentos da mão humana captados por uma webcam."));
push(corpo("O projeto integra três grandes áreas: a visão computacional, responsável por reconhecer e rastrear a mão; a eletrônica embarcada, responsável por traduzir dados em movimento físico; e a fabricação digital, por meio da impressão 3D das peças estruturais da prótese. A união dessas áreas resulta em um sistema de teleoperação de baixo custo, construído integralmente com ferramentas de código aberto, e com forte potencial educacional e assistivo."));

push(h2("1.1 Contextualização"));
push(corpo("Próteses e manipuladores robóticos tradicionais costumam depender de sensores caros, luvas instrumentadas ou eletrodos para captar a intenção de movimento. Esses dispositivos, embora precisos, elevam o custo e dificultam o acesso de estudantes, makers e pequenas instituições de ensino. O avanço recente das bibliotecas de aprendizado de máquina voltadas à visão computacional – que executam em tempo real mesmo em computadores modestos – abriu a possibilidade de substituir esse ferramental por uma única câmera comum."));
push(corpo("O MediaPipe, mantido pelo Google, oferece um modelo pré-treinado de detecção de mãos que identifica 21 pontos articulares por mão com baixa latência (GOOGLE, 2024). Combinado ao OpenCV, para tratamento de imagem, e ao Arduino, para o acionamento de servomotores, esse ferramental viabiliza um sistema completo de captura, processamento e atuação física."));

push(h2("1.2 Problema"));
push(corpo("Como reproduzir, de forma fiel e em tempo real, os movimentos de flexão e extensão dos dedos de uma mão humana em uma mão robótica impressa em 3D, utilizando apenas uma webcam convencional e componentes eletrônicos de baixo custo, sem recorrer a luvas, sensores vestíveis ou hardware especializado?"));

push(h2("1.3 Justificativa"));
push(corpo("A relevância do projeto está na democratização de tecnologias de robótica e visão computacional. Ao demonstrar que uma mão robótica funcional pode ser controlada por gestos captados por uma câmera comum, o trabalho oferece um recurso didático de alto impacto para o ensino de programação, eletrônica e inteligência artificial. Além disso, o conceito serve de prova de viabilidade para aplicações assistivas, como próteses controladas por imitação, e para o controle remoto de manipuladores em ambientes perigosos ou inacessíveis ao ser humano."));
push(corpo("Do ponto de vista acadêmico, o projeto consolida conhecimentos interdisciplinares do curso de Análise e Desenvolvimento de Sistemas, articulando lógica de programação, estruturas de dados, comunicação serial, processamento de imagens e engenharia de software em uma única solução tangível."));

push(h2("1.4 Objetivos"));
push(h3("1.4.1 Objetivo geral"));
push(corpo("Desenvolver um sistema capaz de controlar, em tempo real, uma mão robótica impressa em 3D a partir do rastreamento dos movimentos da mão humana realizado por visão computacional."));
push(h3("1.4.2 Objetivos específicos"));
push(new Paragraph({ numbering: { reference: "obj", level: 0 }, spacing: { line: 360, lineRule: LineRuleType.AUTO, after: 60 },
  children: [t("Capturar e processar a imagem da mão do usuário por meio de uma webcam, utilizando OpenCV;")] }));
push(new Paragraph({ numbering: { reference: "obj", level: 0 }, spacing: { line: 360, lineRule: LineRuleType.AUTO, after: 60 },
  children: [t("Detectar os 21 landmarks da mão em tempo real com a biblioteca MediaPipe Hands;")] }));
push(new Paragraph({ numbering: { reference: "obj", level: 0 }, spacing: { line: 360, lineRule: LineRuleType.AUTO, after: 60 },
  children: [t("Calcular o grau de flexão de cada dedo e converter esse valor em ângulos de servo;")] }));
push(new Paragraph({ numbering: { reference: "obj", level: 0 }, spacing: { line: 360, lineRule: LineRuleType.AUTO, after: 60 },
  children: [t("Estabelecer a comunicação entre o computador e o Arduino UNO via protocolo Firmata;")] }));
push(new Paragraph({ numbering: { reference: "obj", level: 0 }, spacing: { line: 360, lineRule: LineRuleType.AUTO, after: 60 },
  children: [t("Acionar cinco servomotores SG90 que movimentam os dedos da mão impressa em 3D;")] }));
push(new Paragraph({ numbering: { reference: "obj", level: 0 }, spacing: { line: 360, lineRule: LineRuleType.AUTO, after: 120 },
  children: [t("Implementar uma rotina de calibração que ajuste os limites mecânicos de cada dedo.")] }));

push(h2("1.5 Estrutura do trabalho"));
push(corpo("Além desta introdução, o documento organiza-se em quatro seções. A seção 2 apresenta a fundamentação teórica das tecnologias empregadas. A seção 3 descreve o desenvolvimento do sistema, incluindo arquitetura, hardware, software e calibração. A seção 4 discute os resultados obtidos, requisitos, cronograma e riscos. Por fim, a seção 5 traz as considerações finais e as perspectivas de trabalhos futuros."));

/* ---------- 2 FUNDAMENTACAO TEORICA ---------- */
push(h1("2 Fundamentação Teórica"));
push(corpo("Esta seção apresenta os principais conceitos e tecnologias que sustentam o desenvolvimento do projeto, abrangendo desde a visão computacional até os componentes eletromecânicos e os processos de fabricação digital."));

push(h2("2.1 Visão computacional"));
push(corpo("Segundo Szeliski (2022), a visão computacional é o campo da ciência da computação que busca dotar as máquinas da capacidade de interpretar e compreender o conteúdo de imagens e vídeos. A partir de técnicas de processamento de imagem e, mais recentemente, de aprendizado profundo, sistemas de visão conseguem detectar objetos, reconhecer rostos, estimar poses e rastrear movimentos. No contexto deste projeto, a visão computacional é a interface de entrada: substitui sensores físicos pela interpretação direta da imagem da mão do usuário."));

push(h2("2.2 MediaPipe Hands"));
push(corpo("O MediaPipe é um framework de código aberto desenvolvido pelo Google para a construção de pipelines de percepção multimídia (GOOGLE, 2024). Seu módulo Hands utiliza modelos de aprendizado de máquina para localizar a mão na imagem e, em seguida, estimar a posição de 21 pontos de referência (landmarks) tridimensionais, correspondentes às articulações e às pontas dos dedos. Cada landmark fornece coordenadas normalizadas x, y e z, o que permite calcular distâncias e ângulos entre as articulações e, assim, inferir o grau de flexão de cada dedo. A grande vantagem do MediaPipe é a sua eficiência: o modelo executa em tempo real mesmo em CPUs modestas, dispensando hardware gráfico dedicado. De acordo com Zhang et al. (2020), esse desempenho resulta de uma arquitetura em dois estágios — um detector que localiza a palma da mão e um modelo de regressão que estima os landmarks a partir da região recortada —, o que reduz significativamente o custo computacional do rastreamento."));

push(h2("2.3 OpenCV"));
push(corpo("O OpenCV (Open Source Computer Vision Library) é a biblioteca mais difundida para visão computacional e processamento de imagens (BRADSKI; KAEHLER, 2008). No projeto, o OpenCV é responsável por capturar os quadros da webcam, realizar o espelhamento e a conversão de espaços de cor exigidos pelo MediaPipe e renderizar, sobre a imagem, os landmarks e as informações de depuração exibidas ao usuário (OPENCV, 2024). Atua, portanto, como a camada de aquisição e visualização do sistema."));

push(h2("2.4 Arduino e o protocolo Firmata"));
push(corpo("O Arduino UNO é uma placa microcontroladora baseada no ATmega328P, amplamente utilizada em projetos de prototipagem eletrônica por seu baixo custo e sua facilidade de uso (ARDUINO, 2024). Para que o computador comande diretamente os pinos da placa, utiliza-se o protocolo Firmata, carregado no Arduino por meio do firmware StandardFirmata. Do lado do computador, a biblioteca PyFirmata, em Python, abre uma conexão serial via USB e permite escrever ângulos nos pinos configurados como servo, sem a necessidade de recompilar e regravar o microcontrolador a cada ajuste de lógica (PYFIRMATA, 2023)."));

push(h2("2.5 Servomotores SG90"));
push(corpo("Os servomotores SG90 são micro servos de baixo custo controlados por modulação por largura de pulso (PWM). Cada servo possui um eixo capaz de girar entre 0° e 180°, posição determinada pela largura do pulso recebido. No projeto, cinco servos são conectados, por meio de fios de nylon que funcionam como “tendões”, aos dedos da mão impressa em 3D; ao girarem, tracionam ou liberam os dedos, reproduzindo a flexão e a extensão. Por exigirem corrente considerável quando acionados simultaneamente, recomenda-se alimentá-los por uma fonte externa de 5 V, mantendo o terra (GND) comum com o Arduino."));

push(h2("2.6 Impressão 3D e fabricação digital"));
push(corpo("A impressão 3D por deposição de material fundido permite fabricar, a baixo custo, as peças estruturais da mão robótica – palma, dedos articulados e suporte dos servos – a partir de modelos digitais. O uso de filamento PLA, biodegradável e de fácil impressão, viabiliza a rápida prototipagem e a personalização das peças, características essenciais para projetos educacionais e de código aberto."));

/* ---------- 3 DESENVOLVIMENTO ---------- */
push(h1("3 Desenvolvimento do Projeto"));
push(corpo("Esta seção detalha a construção do sistema, desde a visão arquitetural até a implementação do software, passando pela montagem do hardware e pelo processo de calibração que garante a fidelidade dos movimentos."));

push(h2("3.1 Arquitetura geral do sistema"));
push(corpo("A arquitetura do sistema é dividida em quatro camadas sequenciais: aquisição, processamento, comunicação e atuação. A webcam captura a imagem da mão; o computador, executando Python, processa essa imagem com MediaPipe e OpenCV e calcula os ângulos; a biblioteca PyFirmata envia esses ângulos pela porta serial; e o Arduino aciona os servomotores que movimentam a mão impressa em 3D. A Figura 1 sintetiza esse fluxo."));
push(figura("arquitetura.png", 470, 563, "1", "Arquitetura geral do sistema", "o autor (2026)."));

push(h2("3.2 Componentes de hardware"));
push(corpo("O Quadro 1 relaciona os componentes físicos utilizados na construção do protótipo, todos selecionados por critérios de baixo custo e ampla disponibilidade no mercado nacional."));
push(quadroTitulo("1", "Componentes de hardware utilizados"));
push(tabela([3200, 1200, 5680], [
  headerRow(["Componente", "Qtd.", "Função no sistema"], [3200, 1200, 5680]),
  new TableRow({ children: [cell("Webcam USB (720p)", { w: 3200 }), cell("1", { w: 1200, align: AlignmentType.CENTER }), cell("Captura da imagem da mão do usuário.", { w: 5680 })] }),
  new TableRow({ children: [cell("Arduino UNO (ATmega328P)", { w: 3200 }), cell("1", { w: 1200, align: AlignmentType.CENTER }), cell("Recebe os ângulos via USB e gera os sinais PWM dos servos.", { w: 5680 })] }),
  new TableRow({ children: [cell("Servomotor SG90", { w: 3200 }), cell("5", { w: 1200, align: AlignmentType.CENTER }), cell("Movimenta cada um dos cinco dedos da mão.", { w: 5680 })] }),
  new TableRow({ children: [cell("Mão impressa em 3D (PLA)", { w: 3200 }), cell("1", { w: 1200, align: AlignmentType.CENTER }), cell("Estrutura mecânica articulada da prótese.", { w: 5680 })] }),
  new TableRow({ children: [cell("Fonte externa 5 V", { w: 3200 }), cell("1", { w: 1200, align: AlignmentType.CENTER }), cell("Alimenta os servos com corrente suficiente.", { w: 5680 })] }),
  new TableRow({ children: [cell("Fios jumper e nylon (tendões)", { w: 3200 }), cell("—", { w: 1200, align: AlignmentType.CENTER }), cell("Conexões elétricas e transmissão de movimento aos dedos.", { w: 5680 })] }),
]));
push(fonteQuadro("o autor (2026)."));

push(h2("3.3 Montagem e esquema de ligação"));
push(corpo("Cada servomotor possui três fios: sinal, alimentação (5 V) e terra (GND). Os fios de sinal são conectados aos pinos digitais 6 a 10 do Arduino, capazes de gerar PWM. A alimentação dos cinco servos é feita por uma fonte externa de 5 V para evitar sobrecarga na placa, e o terra dessa fonte é interligado ao GND do Arduino, formando um terra comum – condição indispensável para o funcionamento correto dos sinais. A Figura 2 ilustra essas ligações."));
push(figura("esquema_ligacao.png", 600, 410, "2", "Esquema de ligação eletrônica entre Arduino e servomotores", "o autor (2026)."));
push(corpo("O Quadro 2 consolida o mapeamento entre os pinos do Arduino, os servomotores e os dedos correspondentes da mão robótica."));
push(quadroTitulo("2", "Mapeamento entre pinos do Arduino, servos e dedos"));
push(tabela([2520, 2520, 5040], [
  headerRow(["Pino digital", "Servo", "Dedo controlado"], [2520, 2520, 5040]),
  new TableRow({ children: [cell("D6", { w: 2520, align: AlignmentType.CENTER }), cell("Servo 1", { w: 2520, align: AlignmentType.CENTER }), cell("Polegar", { w: 5040 })] }),
  new TableRow({ children: [cell("D7", { w: 2520, align: AlignmentType.CENTER }), cell("Servo 2", { w: 2520, align: AlignmentType.CENTER }), cell("Indicador", { w: 5040 })] }),
  new TableRow({ children: [cell("D8", { w: 2520, align: AlignmentType.CENTER }), cell("Servo 3", { w: 2520, align: AlignmentType.CENTER }), cell("Médio", { w: 5040 })] }),
  new TableRow({ children: [cell("D9", { w: 2520, align: AlignmentType.CENTER }), cell("Servo 4", { w: 2520, align: AlignmentType.CENTER }), cell("Anelar", { w: 5040 })] }),
  new TableRow({ children: [cell("D10", { w: 2520, align: AlignmentType.CENTER }), cell("Servo 5", { w: 2520, align: AlignmentType.CENTER }), cell("Mínimo (mindinho)", { w: 5040 })] }),
]));
push(fonteQuadro("o autor (2026)."));
push(corpo("Antes da montagem física, o circuito foi prototipado virtualmente na plataforma Tinkercad, ambiente de simulação eletrônica que permite validar as ligações e o comportamento dos componentes sem risco de danos ao hardware real. A Figura 8 apresenta o modelo virtual do circuito, no qual os cinco servomotores aparecem conectados aos pinos D6 a D10 do Arduino UNO e alimentados pelos trilhos de uma protoboard, com terra comum entre a placa e a fonte de 5 V."));
push(figura("tinkercad_modelo.png", 600, 462, "8", "Modelo virtual do circuito montado no Tinkercad", "o autor (2026), elaborado no Tinkercad."));

push(h2("3.4 Detecção da mão e landmarks"));
push(corpo("Após a captura do quadro pela webcam, o MediaPipe Hands identifica a mão e retorna 21 landmarks numerados de 0 a 20. O ponto 0 corresponde ao pulso; os pontos 1 a 4 ao polegar; 5 a 8 ao indicador; 9 a 12 ao médio; 13 a 16 ao anelar; e 17 a 20 ao mínimo. A Figura 3 apresenta a disposição desses pontos sobre a mão."));
push(figura("landmarks.png", 560, 462, "3", "Os 21 landmarks da mão detectados pelo MediaPipe", "adaptado de Google MediaPipe (2024)."));

push(h2("3.5 Lógica de mapeamento dedos-servos"));
push(corpo("Para determinar se um dedo está estendido ou flexionado, o sistema compara a posição da ponta do dedo com a de suas articulações intermediárias. Quando a ponta se aproxima da palma, o dedo está flexionado; quando se afasta, está estendido. Esse grau de flexão, normalizado entre 0 e 1, é então convertido linearmente para o intervalo angular de cada servo, definido na calibração. O resultado é um ângulo inteiro, entre os limites de mão aberta e fechada, enviado ao Arduino."));
push(corpo("O diagrama de casos de uso da Figura 4 resume as principais interações entre o usuário e o sistema, incluindo a operação normal e a rotina de calibração."));
push(figura("casos_uso.png", 560, 415, "4", "Diagrama de casos de uso do sistema", "o autor (2026)."));

push(h2("3.6 Fluxo de execução principal"));
push(corpo("O programa principal executa um laço contínuo: captura um quadro, processa-o com o MediaPipe, calcula os ângulos de cada dedo, envia-os ao Arduino e exibe a imagem anotada ao usuário. O laço repete-se a cada quadro, garantindo a resposta em tempo real, e é encerrado quando o usuário pressiona a tecla de saída. A Figura 5 detalha esse fluxo."));
push(figura("fluxo_principal.png", 410, 609, "5", "Fluxograma do laço principal de execução", "o autor (2026)."));

push(h2("3.7 Processo de calibração"));
push(corpo("Como cada servo é montado em uma posição mecânica ligeiramente diferente, é necessário calibrar os ângulos que correspondem à mão totalmente aberta e totalmente fechada. A rotina de calibração conduz o usuário por duas etapas – registrar a posição aberta e, em seguida, a fechada – e armazena esses limites para uso posterior. A Figura 6 apresenta o fluxograma desse processo."));
push(figura("fluxo_calibracao.png", 415, 602, "6", "Fluxograma do processo de calibração", "o autor (2026)."));
push(corpo("Os valores obtidos na calibração do protótipo são apresentados no Quadro 3. Observa-se que alguns servos invertem a relação entre abertura e ângulo, em função do sentido de montagem do braço de tração."));
push(quadroTitulo("3", "Ângulos de calibração dos servomotores"));
push(tabela([2300, 2400, 2680, 2700], [
  headerRow(["Dedo", "Pino", "Ângulo (aberto)", "Ângulo (fechado)"], [2300, 2400, 2680, 2700]),
  new TableRow({ children: [cell("Polegar", { w: 2300 }), cell("D6", { w: 2400, align: AlignmentType.CENTER }), cell("70°", { w: 2680, align: AlignmentType.CENTER }), cell("0°", { w: 2700, align: AlignmentType.CENTER })] }),
  new TableRow({ children: [cell("Indicador", { w: 2300 }), cell("D7", { w: 2400, align: AlignmentType.CENTER }), cell("90°", { w: 2680, align: AlignmentType.CENTER }), cell("180°", { w: 2700, align: AlignmentType.CENTER })] }),
  new TableRow({ children: [cell("Médio", { w: 2300 }), cell("D8", { w: 2400, align: AlignmentType.CENTER }), cell("100°", { w: 2680, align: AlignmentType.CENTER }), cell("180°", { w: 2700, align: AlignmentType.CENTER })] }),
  new TableRow({ children: [cell("Anelar", { w: 2300 }), cell("D9", { w: 2400, align: AlignmentType.CENTER }), cell("70°", { w: 2680, align: AlignmentType.CENTER }), cell("180°", { w: 2700, align: AlignmentType.CENTER })] }),
  new TableRow({ children: [cell("Mínimo", { w: 2300 }), cell("D10", { w: 2400, align: AlignmentType.CENTER }), cell("60°", { w: 2680, align: AlignmentType.CENTER }), cell("180°", { w: 2700, align: AlignmentType.CENTER })] }),
]));
push(fonteQuadro("o autor (2026), a partir do arquivo de calibração do protótipo."));
push(corpo("A Figura 7 ilustra graficamente como o grau de flexão, normalizado entre 0 (mão aberta) e 1 (mão fechada), é mapeado para o ângulo de cada servo, evidenciando inclusive os mapeamentos invertidos."));
push(figura("calibracao_grafico.png", 590, 373, "7", "Curva de mapeamento da calibração dos servomotores", "o autor (2026)."));

push(h2("3.8 Tecnologias e ambiente de desenvolvimento"));
push(corpo("O software foi desenvolvido em Python 3.9, escolhido por sua maturidade no ecossistema de visão computacional e pela ampla disponibilidade de bibliotecas (PYTHON SOFTWARE FOUNDATION, 2024). As principais dependências são o MediaPipe, o OpenCV e o PyFirmata. O firmware StandardFirmata foi gravado no Arduino por meio da IDE oficial. Os testes foram conduzidos em um computador pessoal equipado com webcam USB, demonstrando que o sistema não exige hardware especializado para operar."));

/* ---------- 4 RESULTADOS ---------- */
push(h1("4 Resultados e Discussão"));
push(corpo("O protótipo desenvolvido cumpriu o objetivo central: a mão robótica reproduz, de forma perceptível e fluida, os movimentos de abertura e fechamento dos dedos realizados pelo usuário diante da webcam. Esta seção discute os resultados obtidos, os requisitos atendidos, o planejamento do desenvolvimento e os riscos identificados."));

push(h2("4.1 Funcionamento e desempenho"));
push(corpo("Durante os testes, o sistema manteve resposta em tempo real, com latência perceptível baixa entre o gesto humano e o movimento da prótese. A detecção dos landmarks mostrou-se estável sob iluminação adequada, e a rotina de calibração foi decisiva para alinhar os limites mecânicos de cada dedo às posições de mão aberta e fechada. Verificou-se que a qualidade da iluminação e a estabilidade da fonte de alimentação dos servos são os fatores que mais influenciam a fidelidade do movimento."));

push(h2("4.2 Requisitos do sistema"));
push(corpo("O Quadro 4 apresenta os requisitos funcionais (RF) e não funcionais (RNF) levantados para o projeto, bem como a situação de cada um após o desenvolvimento."));
push(quadroTitulo("4", "Requisitos funcionais e não funcionais"));
push(tabela([1400, 6080, 2600], [
  headerRow(["Código", "Descrição do requisito", "Situação"], [1400, 6080, 2600]),
  new TableRow({ children: [cell("RF01", { w: 1400, align: AlignmentType.CENTER }), cell("Capturar imagem da mão em tempo real pela webcam.", { w: 6080 }), cell("Atendido", { w: 2600, align: AlignmentType.CENTER, color: "2E7D32" })] }),
  new TableRow({ children: [cell("RF02", { w: 1400, align: AlignmentType.CENTER }), cell("Detectar os 21 landmarks da mão.", { w: 6080 }), cell("Atendido", { w: 2600, align: AlignmentType.CENTER, color: "2E7D32" })] }),
  new TableRow({ children: [cell("RF03", { w: 1400, align: AlignmentType.CENTER }), cell("Converter a flexão dos dedos em ângulos de servo.", { w: 6080 }), cell("Atendido", { w: 2600, align: AlignmentType.CENTER, color: "2E7D32" })] }),
  new TableRow({ children: [cell("RF04", { w: 1400, align: AlignmentType.CENTER }), cell("Movimentar os cinco dedos de forma independente.", { w: 6080 }), cell("Atendido", { w: 2600, align: AlignmentType.CENTER, color: "2E7D32" })] }),
  new TableRow({ children: [cell("RF05", { w: 1400, align: AlignmentType.CENTER }), cell("Permitir a calibração dos limites de cada dedo.", { w: 6080 }), cell("Atendido", { w: 2600, align: AlignmentType.CENTER, color: "2E7D32" })] }),
  new TableRow({ children: [cell("RNF01", { w: 1400, align: AlignmentType.CENTER }), cell("Operar com hardware de baixo custo e câmera comum.", { w: 6080 }), cell("Atendido", { w: 2600, align: AlignmentType.CENTER, color: "2E7D32" })] }),
  new TableRow({ children: [cell("RNF02", { w: 1400, align: AlignmentType.CENTER }), cell("Responder em tempo real (baixa latência).", { w: 6080 }), cell("Atendido", { w: 2600, align: AlignmentType.CENTER, color: "2E7D32" })] }),
  new TableRow({ children: [cell("RNF03", { w: 1400, align: AlignmentType.CENTER }), cell("Utilizar exclusivamente ferramentas de código aberto.", { w: 6080 }), cell("Atendido", { w: 2600, align: AlignmentType.CENTER, color: "2E7D32" })] }),
]));
push(fonteQuadro("o autor (2026)."));

push(h2("4.3 Cronograma de desenvolvimento"));
push(corpo("O Quadro 5 resume as etapas de desenvolvimento do projeto ao longo do semestre."));
push(quadroTitulo("5", "Cronograma de desenvolvimento"));
push(tabela([1800, 5680, 2600], [
  headerRow(["Etapa", "Atividade", "Período"], [1800, 5680, 2600]),
  new TableRow({ children: [cell("1", { w: 1800, align: AlignmentType.CENTER }), cell("Pesquisa, definição do escopo e levantamento de requisitos.", { w: 5680 }), cell("Março/2026", { w: 2600, align: AlignmentType.CENTER })] }),
  new TableRow({ children: [cell("2", { w: 1800, align: AlignmentType.CENTER }), cell("Aquisição de componentes e impressão 3D das peças.", { w: 5680 }), cell("Março/2026", { w: 2600, align: AlignmentType.CENTER })] }),
  new TableRow({ children: [cell("3", { w: 1800, align: AlignmentType.CENTER }), cell("Montagem do hardware e testes dos servomotores.", { w: 5680 }), cell("Abril/2026", { w: 2600, align: AlignmentType.CENTER })] }),
  new TableRow({ children: [cell("4", { w: 1800, align: AlignmentType.CENTER }), cell("Integração do MediaPipe e lógica de mapeamento.", { w: 5680 }), cell("Abril/2026", { w: 2600, align: AlignmentType.CENTER })] }),
  new TableRow({ children: [cell("5", { w: 1800, align: AlignmentType.CENTER }), cell("Calibração, testes integrados e ajustes finos.", { w: 5680 }), cell("Maio/2026", { w: 2600, align: AlignmentType.CENTER })] }),
  new TableRow({ children: [cell("6", { w: 1800, align: AlignmentType.CENTER }), cell("Documentação, geração de diagramas e revisão final.", { w: 5680 }), cell("Maio/2026", { w: 2600, align: AlignmentType.CENTER })] }),
]));
push(fonteQuadro("o autor (2026)."));

push(h2("4.4 Análise de riscos"));
push(corpo("O Quadro 6 apresenta os principais riscos identificados durante o projeto, sua probabilidade, impacto e as ações de mitigação adotadas."));
push(quadroTitulo("6", "Análise de riscos do projeto"));
push(tabela([3200, 1500, 1500, 3880], [
  headerRow(["Risco", "Prob.", "Impacto", "Mitigação"], [3200, 1500, 1500, 3880]),
  new TableRow({ children: [cell("Iluminação insuficiente prejudica a detecção.", { w: 3200 }), cell("Média", { w: 1500, align: AlignmentType.CENTER }), cell("Alto", { w: 1500, align: AlignmentType.CENTER }), cell("Operar em ambiente bem iluminado; ajustar parâmetros de confiança.", { w: 3880 })] }),
  new TableRow({ children: [cell("Sobrecarga elétrica nos servos.", { w: 3200 }), cell("Média", { w: 1500, align: AlignmentType.CENTER }), cell("Alto", { w: 1500, align: AlignmentType.CENTER }), cell("Usar fonte externa de 5 V com terra comum ao Arduino.", { w: 3880 })] }),
  new TableRow({ children: [cell("Falha mecânica das peças impressas.", { w: 3200 }), cell("Baixa", { w: 1500, align: AlignmentType.CENTER }), cell("Médio", { w: 1500, align: AlignmentType.CENTER }), cell("Reimprimir peças; reforçar pontos de tração dos tendões.", { w: 3880 })] }),
  new TableRow({ children: [cell("Latência elevada em hardware fraco.", { w: 3200 }), cell("Baixa", { w: 1500, align: AlignmentType.CENTER }), cell("Médio", { w: 1500, align: AlignmentType.CENTER }), cell("Reduzir resolução de captura; otimizar o laço principal.", { w: 3880 })] }),
  new TableRow({ children: [cell("Erro de calibração gera movimento incorreto.", { w: 3200 }), cell("Média", { w: 1500, align: AlignmentType.CENTER }), cell("Médio", { w: 1500, align: AlignmentType.CENTER }), cell("Refazer a rotina de calibração e salvar os limites.", { w: 3880 })] }),
  new TableRow({ children: [cell("Servomotor trava (stall) e passa a girar sem controle, danificando a engrenagem.", { w: 3200 }), cell("Média", { w: 1500, align: AlignmentType.CENTER }), cell("Alto", { w: 1500, align: AlignmentType.CENTER }), cell("Limites de ângulo (10°–170°), histerese e parada de emergência por software.", { w: 3880 })] }),
]));
push(fonteQuadro("o autor (2026)."));

push(h2("4.5 Desafios de hardware e medidas de segurança"));
push(corpo("Durante a fase de testes e integração, o desafio mais significativo foi a falha recorrente dos servomotores SG90, que, em determinadas situações, passavam a girar de forma contínua e descontrolada, tracionando em excesso e rompendo os tendões de nylon. A investigação identificou que a causa raiz comum era o travamento mecânico do servo (stall): sempre que o atuador era forçado a empurrar contra um limite que não conseguia vencer, a corrente disparava e, em poucos segundos, as engrenagens de plástico do SG90 se danificavam, fazendo o motor perder a referência de posição e girar indefinidamente."));
push(corpo("Foram identificados os principais gatilhos desse travamento: o comando de ângulos extremos (0° e 180°), que jogava o dedo contra o batente mecânico; a oscilação rápida entre abrir e fechar, provocada pelo ruído natural na detecção dos landmarks; o reenvio contínuo do comando a cada quadro, que mantinha o servo sob torque permanente; e a tensão excessiva ou o cruzamento dos tendões, que prendiam o movimento. Por possuírem engrenagens de plástico, os micro servos SG90 são particularmente sensíveis a essas condições de esforço."));
push(corpo("Para tornar o sistema robusto e seguro, sobretudo para apresentações públicas, foram implementadas diversas proteções em software, sintetizadas no Quadro 7. Em conjunto, essas medidas eliminam os principais gatilhos de travamento e oferecem mecanismos de interrupção imediata diante de qualquer comportamento anômalo."));
push(quadroTitulo("7", "Medidas de segurança implementadas no controle dos servomotores"));
push(tabela([4680, 5400], [
  headerRow(["Problema identificado", "Medida adotada"], [4680, 5400]),
  new TableRow({ children: [cell("Comando de ângulos extremos (0° e 180°).", { w: 4680 }), cell("Limite de segurança de 10° a 170° (clamp), evitando os batentes mecânicos.", { w: 5400 })] }),
  new TableRow({ children: [cell("Oscilação rápida entre abrir e fechar.", { w: 4680 }), cell("Histerese: zona morta entre os limiares de abertura e fechamento, mantendo o estado quando o valor é intermediário.", { w: 5400 })] }),
  new TableRow({ children: [cell("Acionamento contínuo e torque permanente.", { w: 4680 }), cell("Envio do comando apenas quando o ângulo realmente muda, e não a cada quadro.", { w: 5400 })] }),
  new TableRow({ children: [cell("Giro descontrolado sem forma de interrupção.", { w: 4680 }), cell("Parada de emergência por software (tecla ESC e rotina dedicada) que relaxa todos os servos.", { w: 5400 })] }),
  new TableRow({ children: [cell("Servomotor danificado durante o uso.", { w: 4680 }), cell("Desativação do pino por software (degradação graciosa), mantendo os demais dedos operantes.", { w: 5400 })] }),
  new TableRow({ children: [cell("Comportamento caótico ao energizar.", { w: 4680 }), cell("Ordem de inicialização: estabelecer o sinal de controle antes de ligar a alimentação dos servos.", { w: 5400 })] }),
  new TableRow({ children: [cell("Indisponibilidade ou troca da porta serial.", { w: 4680 }), cell("Autodetecção automática da porta de comunicação do Arduino.", { w: 5400 })] }),
]));
push(fonteQuadro("o autor (2026)."));
push(corpo("Como lição aprendida, recomenda-se, para versões futuras, a substituição dos servomotores SG90 por modelos equivalentes de engrenagem metálica (como o MG90S), que resistem muito melhor a situações de esforço, além da adoção de boas práticas de montagem: não tensionar os tendões ao máximo, separar o trajeto de cada fio e posicionar os braços dos servos de modo a não colidirem entre si."));

/* ---------- 5 CONCLUSAO ---------- */
push(h1("5 Considerações Finais"));
push(corpo("Este trabalho demonstrou a viabilidade de controlar uma mão robótica impressa em 3D em tempo real utilizando apenas uma webcam comum, visão computacional e componentes eletrônicos de baixo custo. A integração entre MediaPipe, OpenCV, PyFirmata e Arduino mostrou-se robusta e eficiente, confirmando que ferramentas de código aberto são suficientes para construir soluções de teleoperação acessíveis."));
push(corpo("Os objetivos propostos foram integralmente alcançados: o sistema captura a mão do usuário, detecta os landmarks, calcula a flexão dos dedos, comunica-se com o Arduino e aciona os servomotores que reproduzem os gestos. A rotina de calibração revelou-se um elemento essencial para a fidelidade dos movimentos, compensando as diferenças mecânicas de montagem de cada servo."));
push(corpo("Entre os principais aprendizados, destaca-se a importância de proteger o acionamento dos atuadores: a adoção de limites de ângulo, histerese e rotinas de parada de emergência mostrou-se determinante para a durabilidade dos servomotores e para a segurança durante as demonstrações públicas, evidenciando que a robustez do controle é tão relevante quanto a precisão do reconhecimento."));
push(corpo("Como trabalhos futuros, sugere-se: implementar o reconhecimento de gestos específicos para comandos discretos; adicionar realimentação tátil ou sensorial à prótese; rastrear ambas as mãos simultaneamente; substituir os micro servos por atuadores de maior torque para aplicações reais; e investigar o uso do sistema como interface de controle para manipuladores remotos e próteses assistivas. Tais aprimoramentos ampliam o alcance do projeto e reforçam o seu potencial educacional, científico e social."));

/* ---------- REFERENCIAS ---------- */
push(new Paragraph({ pageBreakBefore: true, heading: HeadingLevel.HEADING_1, alignment: AlignmentType.CENTER,
  spacing: { before: 0, after: 240, line: 360, lineRule: LineRuleType.AUTO },
  children: [new TextRun({ text: "REFERÊNCIAS", bold: true, allCaps: true, size: 24, font: FONT, color: AZUL })] }));
function ref(runs) {
  return new Paragraph({ alignment: AlignmentType.JUSTIFIED, spacing: { after: 200, line: 360, lineRule: LineRuleType.AUTO },
    children: runs });
}
push(ref([t("ARDUINO. "), t("Arduino UNO Rev3", { italics: true }), t(": documentação oficial da plataforma. [S. l.]: Arduino, 2024. Disponível em: https://www.arduino.cc. Acesso em: 29 maio 2026.")]));
push(ref([t("BRADSKI, G.; KAEHLER, A. "), t("Learning OpenCV: computer vision with the OpenCV library", { italics: true }), t(". Sebastopol: O’Reilly Media, 2008.")]));
push(ref([t("GOOGLE. "), t("MediaPipe Hands", { italics: true }), t(": real-time hand tracking. [S. l.]: Google, 2024. Disponível em: https://developers.google.com/mediapipe. Acesso em: 29 maio 2026.")]));
push(ref([t("OPENCV. "), t("Open Source Computer Vision Library", { italics: true }), t(": documentação. [S. l.]: OpenCV, 2024. Disponível em: https://opencv.org. Acesso em: 29 maio 2026.")]));
push(ref([t("PYTHON SOFTWARE FOUNDATION. "), t("Python 3.9 documentation", { italics: true }), t(". [S. l.]: PSF, 2024. Disponível em: https://docs.python.org. Acesso em: 29 maio 2026.")]));
push(ref([t("PYFIRMATA. "), t("pyFirmata: Python interface for the Firmata protocol", { italics: true }), t(". [S. l.]: PyPI, 2023. Disponível em: https://pypi.org/project/pyFirmata. Acesso em: 29 maio 2026.")]));
push(ref([t("SZELISKI, R. "), t("Computer vision: algorithms and applications", { italics: true }), t(". 2. ed. Cham: Springer, 2022.")]));
push(ref([t("ZHANG, F. "), t("et al. MediaPipe Hands: on-device real-time hand tracking", { italics: true }), t(". arXiv:2006.10214, 2020.")]));

/* ===========================================================================
   MONTAGEM DO DOCUMENTO
   =========================================================================== */
const preTextuais = [
  ...capa,
  new Paragraph({ pageBreakBefore: true, children: [new TextRun({ text: "" })] }), ...folhaRosto.slice(0),
  new Paragraph({ pageBreakBefore: true, children: [new TextRun({ text: "" })] }), ...dedicatoria,
  new Paragraph({ pageBreakBefore: true, children: [new TextRun({ text: "" })] }), ...agradecimentos,
  new Paragraph({ pageBreakBefore: true, children: [new TextRun({ text: "" })] }), ...epigrafe,
  new Paragraph({ pageBreakBefore: true, children: [new TextRun({ text: "" })] }), ...resumo,
  new Paragraph({ pageBreakBefore: true, children: [new TextRun({ text: "" })] }), ...abstract,
  new Paragraph({ pageBreakBefore: true, children: [new TextRun({ text: "" })] }), ...listaFiguras,
  new Paragraph({ pageBreakBefore: true, children: [new TextRun({ text: "" })] }), ...listaQuadros,
  new Paragraph({ pageBreakBefore: true, children: [new TextRun({ text: "" })] }), ...listaSiglas,
  new Paragraph({ pageBreakBefore: true, children: [new TextRun({ text: "" })] }), ...histRev,
  new Paragraph({ pageBreakBefore: true, children: [new TextRun({ text: "" })] }), ...sumario,
];

const doc = new Document({
  creator: "Joshua Borsatto",
  title: "Mao Robotica Controlada por MediaPipe",
  description: "Documentacao academica do projeto de mao robotica controlada por visao computacional.",
  features: { updateFields: true },
  styles: {
    default: { document: { run: { font: FONT, size: 24 } } },
    paragraphStyles: [
      { id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { size: 24, bold: true, font: FONT, color: AZUL }, paragraph: { outlineLevel: 0, spacing: { before: 360, after: 200 } } },
      { id: "Heading2", name: "Heading 2", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { size: 24, bold: true, font: FONT, color: AZUL }, paragraph: { outlineLevel: 1, spacing: { before: 280, after: 160 } } },
      { id: "Heading3", name: "Heading 3", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { size: 24, bold: true, italics: true, font: FONT, color: CINZA }, paragraph: { outlineLevel: 2, spacing: { before: 220, after: 140 } } },
      // Titulo pre-textual: mesmo visual dos titulos, mas SEM outlineLevel -> nao aparece no Sumario
      { id: "TituloPre", name: "Titulo Pre Textual", basedOn: "Normal", next: "Normal",
        run: { size: 24, bold: true, font: FONT, color: AZUL },
        paragraph: { alignment: AlignmentType.CENTER, spacing: { before: 200, after: 240, line: 360, lineRule: LineRuleType.AUTO } } },
      // Estilos do Sumario (TOC) - compactos para caber em uma pagina
      { id: "TOC1", name: "toc 1", basedOn: "Normal", next: "Normal",
        run: { size: 24, font: FONT }, paragraph: { spacing: { before: 0, after: 36, line: 252, lineRule: LineRuleType.AUTO } } },
      { id: "TOC2", name: "toc 2", basedOn: "Normal", next: "Normal",
        run: { size: 24, font: FONT }, paragraph: { indent: { left: 283 }, spacing: { before: 0, after: 36, line: 252, lineRule: LineRuleType.AUTO } } },
      { id: "TOC3", name: "toc 3", basedOn: "Normal", next: "Normal",
        run: { size: 24, font: FONT }, paragraph: { indent: { left: 567 }, spacing: { before: 0, after: 36, line: 252, lineRule: LineRuleType.AUTO } } },
    ],
  },
  numbering: {
    config: [
      { reference: "obj", levels: [{ level: 0, format: LevelFormat.LOWER_LETTER, text: "%1)", alignment: AlignmentType.LEFT,
        style: { paragraph: { indent: { left: 1191, hanging: 340 } } } }] },
    ],
  },
  sections: [{
    properties: {
      page: {
        size: { width: 12240, height: 15840 },
        margin: { top: 1820, right: 1080, bottom: 1400, left: 1080, header: 990, footer: 1203 },
      },
    },
    headers: {
      default: new Header({ children: [new Paragraph({
        alignment: AlignmentType.RIGHT,
        border: { bottom: { style: BorderStyle.SINGLE, size: 4, color: "AAB7C4", space: 4 } },
        spacing: { after: 0 },
        children: [new TextRun({ text: "Centro Universitário Fasipe – UNIFASIPE", size: 16, font: FONT, color: CINZA })] })] }),
    },
    footers: {
      default: new Footer({ children: [new Paragraph({
        alignment: AlignmentType.CENTER,
        border: { top: { style: BorderStyle.SINGLE, size: 4, color: "AAB7C4", space: 4 } },
        spacing: { before: 0 },
        children: [new TextRun({ text: "", size: 16, font: FONT, color: CINZA }),
          new TextRun({ children: [PageNumber.CURRENT], size: 16, font: FONT, color: CINZA })] })] }),
    },
    children: [...preTextuais, ...corpoDoc],
  }],
});

Packer.toBuffer(doc).then(buffer => {
  fs.writeFileSync(OUT, buffer);
  console.log("OK -> " + OUT + " (" + buffer.length + " bytes)");
}).catch(err => { console.error("ERRO:", err); process.exit(1); });

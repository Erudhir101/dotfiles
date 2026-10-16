---
name: tiss-validacao-x4
description: 'Valida XMLs contra o padrão TISS 4.x da ANS (Agência Nacional de Saúde Suplementar). Use quando o usuário pedir para validar XML TISS, verificar estrutura TISS, checar campos obrigatórios TISS v4, validar guias, analisar campos extras ou vazios em XML da ANS, verificar conformidade TISS 4.01.00, validar relacaoGuias, dadosProtocolo, cabecalho TISS, ou mencionar "TISS", "ANS", "validação x4", "XML saúde", "guia TISS", "registroANS".'
argument-hint: 'Caminho do arquivo XML TISS a validar (ex: recurso.xml)'
---

# Validação de XML — Padrão TISS 4.x (ANS)

## Quando Usar
- Validar se um XML segue o padrão TISS 4.01.00 da ANS
- Identificar campos obrigatórios ausentes em `relacaoGuias`, `dadosProtocolo` ou `cabecalho`
- Detectar campos extras ou fora do padrão
- Verificar e corrigir o `<ans:registroANS>` (código da operadora)
- Gerar relatório de conformidade estrutural

---

## Estrutura TISS 4.01.00 — Referência Rápida

### Campos Obrigatórios em `ans:relacaoGuias`
| Campo | Tipo |
|---|---|
| `numeroGuiaPrestador` | Obrigatório |
| `numeroGuiaOperadora` | Obrigatório |
| `numeroCarteira` | Obrigatório |
| `dataInicioFat` | Obrigatório |
| `situacaoGuia` | Obrigatório |
| `valorInformadoGuia` | Obrigatório |
| `valorProcessadoGuia` | Obrigatório |
| `valorLiberadoGuia` | Obrigatório |
| `valorGlosaGuia` | Obrigatório |

**Opcionais:** `senha`, `motivoGlosaGuia`, `dataFimFat`, `nomeContratado`, `nomeProfissional`, `numeroConselhoProfissional`, `UF`, `codigoCBO`

**Condicional:** Se `motivoGlosaGuia` presente → deve conter `codigoGlosa` e `descricaoGlosa`

### Campos Obrigatórios em `ans:dadosProtocolo`
`numeroLotePrestador`, `numeroProtocolo`, `dataProtocolo`, `situacaoProtocolo`, `relacaoGuias` (mínimo 1), `valorInformadoProtocolo`, `valorProcessadoProtocolo`, `valorLiberadoProtocolo`, `valorGlosaProtocolo`

### Campos Obrigatórios em `ans:cabecalho`
`identificacaoTransacao` (com `tipoTransacao`, `sequencialTransacao`, `dataRegistroTransacao`, `horaRegistroTransacao`), `origem` (com `registroANS`), `destino` (com `identificacaoPrestador`), `Padrao`

---

## Procedimento de Validação

### 1. Formatar o XML
Se o XML estiver minificado (numa única linha), formatar primeiro:
```bash
python formatar_xml.py arquivo.xml --codigo-operadora <REGISTRO_ANS>
```
Isso:
- Adiciona indentação de 2 espaços
- Substitui `<ans:registroANS>` pelo código da operadora informado
- Lista campos vazios detectados

### 2. Validação Estrutural (Python)
Usar `tiss_estruturas.py` — importar e chamar `gerar_relatorio_estrutural()`:
```python
import xml.etree.ElementTree as ET
from tiss_estruturas import gerar_relatorio_estrutural

tree = ET.parse('arquivo_formatado.xml')
relatorio = gerar_relatorio_estrutural(tree)

print(f"Total de guias: {relatorio['total_guias']}")
print(f"Guias válidas: {relatorio['guias_validas']}")
print(f"Guias inválidas: {relatorio['guias_invalidas']}")
print(f"Campos faltando: {relatorio['campos_faltando_por_tipo']}")
print(f"Campos extras: {relatorio['campos_extras_por_tipo']}")
print(f"Problemas: {relatorio['problemas']}")
```

### 3. Análise de Campos Extras com IA (opcional)
Se houver campos extras, usar `GroqAnalyzer` para sugerir ações (MANTER/EXCLUIR):
```python
from grok_analyzer import GroqAnalyzer
analyzer = GroqAnalyzer()
resultado = analyzer.analisar_campos_extras(campos_extras, contexto="TISS")
```
Requer `GROQ_API_KEY` configurado no `.env`.

### 4. Via Interface Web
Subir o servidor Flask e usar a interface visual:
```bash
python app.py
# Acessar: http://localhost:5000
```

---

## Checklist de Conformidade TISS v4

- [ ] XML bem-formado (parse sem erros)
- [ ] Namespace correto: `http://www.ans.gov.br/padroes/tiss/schemas`
- [ ] `<ans:registroANS>` preenchido com código ANS correto
- [ ] `<ans:cabecalho>` com todos os campos obrigatórios
- [ ] `<ans:dadosProtocolo>` completo
- [ ] Cada `<ans:relacaoGuias>` com os 9 campos obrigatórios
- [ ] `<ans:motivoGlosaGuia>` contém `codigoGlosa` e `descricaoGlosa` quando presente
- [ ] Campos vazios ou com apenas espaços foram tratados
- [ ] Campos extras avaliados (MANTER ou EXCLUIR conforme padrão)

---

## Arquivos do Projeto

| Arquivo | Função |
|---|---|
| `tiss_estruturas.py` | Estruturas e funções de validação TISS 4.01.00 |
| `formatar_xml.py` | Formata e detecta campos vazios no XML |
| `grok_analyzer.py` | Análise IA de campos extras via Groq |
| `app.py` | Interface web Flask para validação |
| `PADRAO_CAMPOS.csv` | Referência de campos do padrão |
| `BASE_FLAT.csv` | Base de referência flat para comparação |

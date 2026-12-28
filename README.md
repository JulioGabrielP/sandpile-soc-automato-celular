# Pilha de areia abeliana e criticalidade auto-organizada

Trabalho da disciplina Fundamentos de Autômatos Celulares (BSI-UFRPE, 2026.2).

## Pergunta de pesquisa

A lei de potência das avalanches (expoente -1 em Schiff, Fig. 5.23) se mantém em grades maiores?

## Modelo

| Item | Definição |
|---|---|
| Grade | L × L sítios ativos, cercada por um anel de sorvedouros |
| Estados | estáveis {0,1,2,3}; instável z ≥ 4 |
| Vizinhança | von Neumann |
| Contorno | aberto (os grãos que saem se perdem) |
| Regra | z → z − 4 e cada vizinho ganha 1 |
| Atualização | síncrona dentro da avalanche |
| Acionamento | um grão em sítio uniforme, só com a grade estável |

## Ambiente

- Python 3.12 ou superior.
- NumPy.
- Numba para aceleração dos laços de simulação.
- SciPy.
- Matplotlib.
- Pytest.

## Como executar

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt

python -m pytest -q                # testes
python scripts/run_experiments.py --quick   # teste rápido (grava em results/quick)
python scripts/run_experiments.py  # experimento completo (poucos minutos em 2 núcleos)
python scripts/analyze.py          # results/summary.json e results/tables.md
python scripts/make_figures.py     # figures/*.png e *.pdf
```

O experimento completo usa L = 20, 40, 64, 128 e 256, com 10 réplicas
independentes de 200 000 grãos por tamanho (após o aquecimento de
max(10 L², 20 000) grãos). As sementes são fixas e ficam salvas nos `.npz`.

## Resultados

Tabelas completas em [`results/tables.md`](results/tables.md).

- **Validação:** o tamanho médio simulado por grão difere em menos de 0,1% do valor
  exato obtido da equação do passeio aleatório, em todos os L.
- **Reprodução do livro:** em L = 20 e 40, janela [1, L²/4], o expoente fica entre
  0,99 e 1,07, conforme L e o método de ajuste.
- **Grades maiores:** o expoente ajustado cresce com L (máxima verossimilhança,
  [1, L²/4]: 0,991 em L = 20 e 1,076 em L = 256).
- **Lei de potência pura:** a distância de Kolmogorov-Smirnov supera o valor
  crítico aproximado de 5% em todas as janelas testadas.
- **Escala de tamanho finito:** dσ(q)/dq é praticamente constante para a área
  (cerca de 2,05 para q > 1), mas cresce para tamanho e duração. Isso é
  incompatível com uma forma de escala simples para essas duas medidas, nas
  grades testadas.
- **Cuidado metodológico:** a reta no log-log depende da janela e do tamanho da
  amostra (compare as colunas "agregado" e "média das réplicas").

![Expoente em função de L](figures/fig4_expoente_vs_L.png)

## Limitações

- L ≤ 256: os dados não determinam o expoente no limite de grade infinita.
- Os erros do MLE vêm da dispersão entre réplicas e não incluem a escolha da janela.
- As janelas de ajuste foram comparadas depois de ver os dados; por isso todas
  são relatadas.

## Estrutura

```text
src/sandpile/   modelo, referência, teoria, estatística, simulação
scripts/        experimentos, análise, figuras
tests/          testes automatizados
results/        histogramas (.npz), summary.json, tables.md
figures/        figuras em PNG (300 dpi) e PDF
paper/          artigo (LaTeX e PDF)
```

## Artigo

O artigo científico será disponibilizado em `paper/artigo.pdf` (fonte LaTeX em `paper/main.tex`; as figuras usadas
estão copiadas em `paper/figures/`).

## Uso de inteligência artificial

Os prompts e as interações com ferramentas de IA utilizados no desenvolvimento estão documentados em [PROMPTS_IA.md](PROMPTS_IA.md).

**Autor:** Júlio Gabriel Pereira da Silva (BSI, UFRPE).

## Referência principal

Schiff, J. L. *Cellular Automata: A Discrete View of the World*. Wiley, 2008.

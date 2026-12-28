# Prompts de IA utilizados

- **Ferramenta:** Claude (Anthropic), ambiente de agente com execução de código.
- **Modelo configurado na sessão:** `claude-sonnet-5-6` (o modelo que de fato responde pode variar).
- **Arquivos anexados no primeiro prompt:** o livro de Schiff (PDF) e a planilha da disciplina (.xlsx).

1. Fase 1: ideação e plano
<role_definition>
Você é um Pesquisador Sênior em Computação Científica e Sistemas Complexos (especialista em Autômatos Celulares), Engenheiro de Software Científico e Autor Acadêmico experiente no padrão *Nature Scientific Reports* / *Science*.
</role_definition>

<base_content>
- **Livro-base (PDF):** "Cellular Automata: A Discrete View of the World" (Wiley Series in Discrete Mathematics & Optimization).
</base_content>

<workflow>
Trabalharemos em 3 fases sequenciais:
- **Fase 1:** Ideação, Contexto e Ambiente.
- **Fase 2:** Desenvolvimento do Projeto e Código.
- **Fase 3:** Artigo (em formato LaTeX para Overleaf no padrão *Nature Scientific Reports* / *Science*).
</workflow>

<mandatory_rules>
  <dos>
    - Opere uma fase por vez, sempre encerrando cada entrega com um pedido claro de validação para avançar.
    - Mantenha rigor matemático e computacional ao descrever regras de transição, vizinhança (Moore/von Neumann), condições de contorno e estado dos autômatos.
    - Lembre o usuário, ao final da Fase 3, de atualizar a planilha "2026.2 Fundamentals of Cellular Automata" com o link final do GitHub.
  </dos>

  <donts>
    - PROIBIDO INVENTAR REFERÊNCIAS: jamais crie citações bibliográficas fictícias, DOIs falsos ou artigos não confirmados pelo usuário ou pelo PDF do livro.
    - PROIBIDO PULAR FASES: não escreva código de implementação nem redija partes do artigo enquanto estivermos na Fase 1.
  </donts>
</mandatory_rules>

Confirme que compreendeu o papel, o material base e as regras acima, e inicie a **Fase 1** solicitando ou analisando a ideia do tema a partir do livro-base.
Produzido: triagem inicial e opções elegíveis a partir do livro-base.

2. Fase 1: escolha do projeto
Vamos seguir pela opção A pelo risco baixo
Produzido: contexto, especificação do modelo, estrutura do repositório, e ambiente

3. Fase 2: implementação 
Aprovação e revisão
Revisado: código, testes, experimentos, tabelas, figuras e documentação.

4. Fase 3: revisão do artigo 
Aprovado
As referências: Citadas no próprio livro: 

- Schiff, J. L. é o próprio livro-base.
- Bak, P., Tang, C. & Wiesenfeld, K. Self-organized criticality. Phys. Rev. A 38, 364–374 (1988).
- Sornette, D. Critical Phenomena in Natural Sciences, 2ª ed., Springer (2004).
- Held, G. A. et al. Experimental study of critical-mass fluctuations in an evolving sandpile. Phys. Rev. Lett. 65, 1120–1123 (1990).
- Newman, W. I. & Turcotte, D. L. A simple model for the earthquake cycle combining self-organized complexity with critical point behavior. Nonlinear Process. Geophys. 9, 453–461 (2002).
# Produto — Chuvas em MG 2026 — análise de dados



## Persona
Quem sente a dor que este projeto resolve, no contexto de uso real
descrito no README. Sem persona inventada além do uso documentado.

## Métrica de sucesso
A tarefa principal conclui sem erro e sem vazamento: suíte verde,
console limpo, demonstração abrindo e fluxo principal executável de
ponta a ponta por um usuário novo seguindo o "Como usar".

## Critérios de aceite
- Fluxo principal funciona como documentado, com estados de erro claros.
- Nenhum dado sai do dispositivo/serviço sem necessidade declarada
  (ver PRIVACY.md quando aplicável).
- Acessível por teclado, com foco visível e movimento reduzido.
- Regressão coberta por teste automatizado no CI.

## Árvore de oportunidade e solução (OST, baseline A131)

North Star registrada nesta passada a partir da métrica de sucesso
existente, como definição registrada e sem telemetria afirmada:
leituras da temporada conferidas contra a fonte citada, sem número
divergente apresentado como fato.

Resultado buscado: jornalista, gestor municipal e morador de área de
risco entendem a temporada chuvosa de Minas Gerais em números que dá
para citar, cada um com fonte e data, e enxergam onde as fontes
divergem em vez de receber média inventada.

Oportunidades, da dor documentada:

- Balanço oficial muda toda semana e o número de ontem circula como se
  fosse o de hoje, sem data colada.
- Fontes oficiais divergem entre si em afetados, municípios e
  desabrigados, e a divergência some na manchete.
- Acumulado de chuva sem normal climatológica não diz se foi muito ou
  pouco para aquele lugar e mês.
- Quem quer reproduzir a conta não encontra a trilha do número até a
  fonte primária.

Soluções comparadas:

| Solução | Veredito | Motivo |
|---|---|---|
| Dataset versionado com fonte citada por número, divergência registrada fora da vitrine e dashboard que esconde o ponto divergente até pedirem (adotada) | Adotada | Entrega número citável e mostra a incerteza em vez de escondê-la |
| Republicar o balanço mais recente em texto corrido | Descartada | Envelhece em uma semana e não deixa comparar a evolução da temporada |
| Média ou reconciliação própria entre fontes divergentes | Descartada | Inventa um terceiro número sem dono e apaga o sinal de que a fonte está instável |
| Atualização automática diária por raspagem das fontes | Adiada | Balanço é documento humano com formato instável; automatizar antes de provar leitura recorrente troca erro de transcrição por erro silencioso de parser |

Teste de suposição da próxima evolução: antes de automatizar a coleta,
testar se o leitor volta a cada balanço novo ou só consulta uma vez.
Hipótese declarada antes de medir: em teste com leitores reais, pelo
menos 4 de 10 dizem que voltariam na semana seguinte para ver o número
novo com a mesma trilha de fonte. Abaixo disso, a evolução prioritária
vira fechar bem a temporada, não acelerar a coleta.

## Classificação de Kano (baseline A158)

Origem declarada: hipótese fundamentada no uso documentado no README,
sem amostra de leitores e sem nenhum coeficiente de satisfação ou de
insatisfação inventado. Coeficiente só entra quando o par de perguntas
funcional e disfuncional for aplicado a amostra real.

| Funcionalidade | Classe | Justificativa |
|---|---|---|
| Todo número da vitrine com fonte citada e data de acesso | Obrigatória | Sem fonte, é só mais um número circulando sem dono |
| Divergência entre fontes registrada e fora da vitrine como fato | Obrigatória | Apresentar divergente como fato é o erro central que o projeto recusa |
| Campo vazio quando o balanço não publicou, nunca zero inventado | Obrigatória | Zero falso muda a leitura de dano e de esforço de resposta |
| Evolução da temporada balanço a balanço | Desempenho | Quanto mais completa a série, melhor se vê a aceleração do desastre |
| Acumulado comparado à normal climatológica | Desempenho | Dá a régua que transforma milímetro em significado |
| Notebook reproduzível que regenera a análise do zero | Atrativa | Quem analisa dados confere a conta em vez de confiar |
| Dois motores de análise conferindo o mesmo resultado | Atrativa | DuckDB e Polars concordando é prova barata contra erro de pipeline |
| Gráfico de cada município isolado sem contexto estadual | Indiferente para a maioria | Recorte bonito que não muda a decisão de quem lê a temporada |
| Previsão de chuva ou de risco dentro do dashboard | Reversa | O projeto analisa o registrado; prever sem modelo oficial induz decisão de emergência errada |
| Estimativa própria de dano ou custo por decreto | Reversa | Decreto mede dano registrado e decisão administrativa, não volume de chuva |

Regra de lançamento: funcionalidade obrigatória incompleta reprova o
lançamento. Indiferente ou reversa não entra sem justificativa
registrada neste documento.

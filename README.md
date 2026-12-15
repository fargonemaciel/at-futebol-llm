# Análise de partidas de futebol com LLM

Aplicação para explorar dados de partidas da StatsBomb, consultar perfis
de jogadores e gerar sumarizações e narrações com inteligência artificial.

O projeto apresenta duas interfaces independentes:

- FastAPI: consultas e geração de textos por requisições HTTP.
- Streamlit: exploração visual e conversa com um agente LangChain.

As interfaces compartilham as funções de consulta e processamento.
O Streamlit funciona sem que o servidor FastAPI esteja executando.

## Funcionalidades

- Seleção da partida por ID, dentro da competição e temporada escolhidas.
- Perfil com passes, finalizações, desarmes e minutos jogados.
- Filtros de eventos, incluindo gols, assistências e cartões.
- Comparação de jogadores em tabela e gráfico.
- Sumarização e narração nos estilos formal, humorístico e técnico.
- Agente ReAct com ferramentas para consultar líderes, eventos e comparar jogadores.

Os textos usam o modelo `openai/gpt-oss-20b`, acessado pelo Groq
por meio de `ChatOpenAI`.

## Configuração

Ambiente utilizado no desenvolvimento: Windows, Git Bash e Python 3.14.
É necessário acesso à internet e uma chave válida do Groq.

Na pasta do projeto, crie e ative um ambiente virtual.
Foi utilizado um caminho externo e curto:

```bash
python -m venv "C:/Python Projects/venvs/at-futebol"
source "/c/Python Projects/venvs/at-futebol/Scripts/activate"
```

Instale as dependências:

```bash
python -m pip install -r requirements.txt
```

Configure a chave no terminal:

```bash
read -rsp "Cole sua chave do Groq e pressione Enter: " GROQ_API_KEY
```

Cole a chave quando solicitado e pressione Enter. Ela não será exibida.
Depois execute:

```bash
echo
export GROQ_API_KEY
```

A variável deve estar configurada no terminal que iniciará a aplicação.
A chave não deve ser incluída no código ou no repositório.

## Executar o Streamlit

```bash
python -m streamlit run app.py
```

Abra http://localhost:8501.

Selecione competição, temporada e partida na barra lateral.
Use as páginas para explorar os dados, gerar textos ou conversar
com o assistente.

Exemplos de perguntas:

- Quem deu mais passes na partida?
- Quem teve mais finalizações no primeiro tempo?
- Compare esses dois jogadores.
- Quais cartões ocorreram no primeiro tempo da prorrogação?

O histórico da conversa fica separado por partida durante a sessão.

## Executar a FastAPI

```bash
python -m uvicorn api.principal:app --reload
```

Abra http://127.0.0.1:8000/docs para testar as rotas.

| Método | Endpoint | Função |
|---|---|---|
| POST | /player_profile | Consultar perfil do jogador. |
| POST | /match_summary | Gerar sumarização. |
| POST | /match_narration | Gerar narração no estilo escolhido. |

### Perfil do jogador

Entrada em `/player_profile`:

```json
{
  "partida_id": 3922240,
  "jogador": "Mohamed Hamdy Sharaf",
  "equipe": "Egypt"
}
```

Saída observada:

```json
{
  "jogador": "Mohamed Hamdy Sharaf",
  "equipe": "Egypt",
  "passes": 25,
  "finalizacoes": 0,
  "desarmes": 4,
  "minutos_jogados": 56.55
}
```

### Sumarização

Entrada em `/match_summary`:

```json
{
  "partida_id": 3922240
}
```

A resposta contém `partida_id` e `resumo`.
Nesta partida, o texto informa empate por 1 a 1 após a prorrogação
e vitória de Congo DR por 8 a 7 na disputa de pênaltis.

A abertura com o resultado é construída em Python.
O LLM transforma os acontecimentos selecionados em uma descrição textual.

### Narração

Entrada em `/match_narration`:

```json
{
  "partida_id": 3922240,
  "estilo": "humoristico"
}
```

A resposta contém `partida_id`, `estilo` e `narracao`.
Os estilos aceitos são `formal`, `humoristico` e `tecnico`.
A redação é gerada pelo modelo e pode variar.

## Organização

- `app.py`: inicialização e navegação do Streamlit.
- `pages/`: páginas da interface.
- `api/`: inicialização, rotas e modelos Pydantic da FastAPI.
- `utils/`: consulta, estatísticas, minutos, contexto e geração de textos.
- `agente/`: ferramentas e configuração do agente.
- `teste_*.py`: scripts de verificação manual.
- `requirements.txt`: dependências do ambiente.

## Definições e limitações

- Passes são tentativas, incluindo passes incompletos.
- Finalizações correspondem aos eventos `Shot`.
- Desarmes correspondem aos eventos `Duel` do subtipo `Tackle`,
  sem restringir a contagem aos bem-sucedidos.
- Minutos são decimais, incluem acréscimos e excluem intervalos.
  Saídas temporárias continuam contando como participação.
- A disputa de pênaltis é separada do placar e das estatísticas da partida.
- As contagens são calculadas em Python. O agente escolhe ferramentas
  e interpreta seus retornos.
- Textos gerados podem conter imprecisões e exigem conferência.
- O funcionamento depende da disponibilidade dos dados e dos serviços externos.

## Verificações realizadas

Foram testados perfis, filtros, comparação, geração de textos,
encadeamento de ferramentas e continuidade da conversa.

Na partida 3922240, Arthur Masuaku liderou os passes com 92.
Meschak Elia e Mostafa Mohamed empataram nas finalizações do
primeiro tempo, com duas cada.

Também foi realizada uma rodada de conferência com outra partida,
incluindo a separação dos históricos de conversa.

Na API, foram conferidos os retornos 422 para ID negativo e estilo
inválido, além do retorno 404 para jogador não encontrado.

## Origem e fonte

Este trabalho amplia o projeto desenvolvido anteriormente:
https://github.com/fargonemaciel/analise-esportiva-statsbomb-streamlit

Fonte dos dados: StatsBomb Open Data, consultada com StatsBombPy.
https://github.com/statsbomb/open-data
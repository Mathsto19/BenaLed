# BenaLed - Repositorio Oficial

Bem-vindo ao **BenaLed**, um software local para desenho em grade 32x32.

O BenaLed roda no Windows, sobe um servidor local em `127.0.0.1` e abre a interface no navegador em modo aplicativo. A interface permite desenhar, importar foto/video/GIF, escolher modelos prontos e acessar uma tela administrativa do proprio software.

Este repositorio cobre apenas o aplicativo local para Windows.

Este repositorio reune:

- **Codigo fonte em Python** para execucao, manutencao e evolucao do projeto.
- **Area de aplicativo Windows** para distribuicao empacotada.

---

## Sobre o Projeto

O BenaLed foi desenvolvido como uma interface simples para criacao de desenhos em uma grade digital. A ferramenta disponibiliza uma tela principal para o usuario final e uma tela administrativa para ajustar regras de uso do proprio aplicativo.

A ferramenta permite:

- desenho em grade 32x32;
- selecao de cores, borracha, modo colorido e historico de desfazer/refazer;
- importacao de imagens, videos e GIFs;
- modelos prontos de pixel art;
- modo administrativo em `/admin`;
- controle de fila e tempo de turno;
- execucao local sem servidor externo.

---

## Compatibilidade

| Sistema Operacional | Execucao principal | Executavel |
|---------------------|-------------------|------------|
| Windows 10/11       | `BenaLed.py`      | `BenaLed.exe`, quando empacotado |

> Este projeto esta documentado apenas para Windows.

---

## Estrutura do Repositorio

```text
BenaLed/
|-- Aplicativo/
|   |-- README.md
|   `-- Leia-me.txt
|-- Codigo Fonte/
|   |-- BenaLed.py
|   |-- requirements.txt
|   |-- README.md
|   `-- app/
|       |-- index.html
|       |-- admin.html
|       |-- app.js
|       |-- style.css
|       |-- favicon.ico
|       |-- gifuct-js.min.js
|       `-- Complemento/
|           `-- spfc.gif
|-- LICENSE
`-- README.md
```

---

## Componentes

### 1. Codigo Fonte

Contem a implementacao principal do BenaLed.

Arquivos principais:

- `Codigo Fonte/BenaLed.py`: aplicacao principal.
- `Codigo Fonte/requirements.txt`: dependencias Python.
- `Codigo Fonte/app/`: interface web local e arquivos estaticos.

Manual especifico:

- `Codigo Fonte/README.md`

### 2. Aplicativo

Pasta destinada a versao empacotada para Windows. Se a distribuicao recebida incluir `BenaLed.exe`, ele deve ser executado diretamente por essa pasta. Caso contrario, use a execucao pelo codigo fonte.

Manual especifico:

- `Aplicativo/README.md`

---

## Como Executar pelo Codigo Fonte

### 1. Entrar na pasta do codigo

```powershell
cd "C:\Users\mathe\Downloads\BenaLed\Codigo Fonte"
```

### 2. Instalar dependencias

```powershell
python -m pip install -r requirements.txt
```

### 3. Executar o BenaLed

```powershell
python BenaLed.py
```

O aplicativo abre automaticamente no navegador. A URL local e gerada na inicializacao.

Para abrir direto na area administrativa:

```powershell
python BenaLed.py --admin
```

---

## Execucao com Parametros

| Parametro | Funcao |
|-----------|--------|
| `--admin` | Abre direto na tela administrativa. |
| `--windowed` | Abre sem forcar tela cheia. |
| `--no-browser` | Sobe o servidor local sem abrir navegador. |

---

## Telas

| Tela | Caminho | Finalidade |
|------|---------|------------|
| Usuario | `/` | Desenho, cores, modelos, foto e video. |
| Administrativa | `/admin` | Modo de exibicao, modo fila, politicas de turno e lista de usuarios. |

---

## Requisitos Tecnicos

- Sistema operacional: Windows 10 ou Windows 11.
- Python: 3.10 ou superior, para execucao pelo codigo fonte.
- Navegador instalado, preferencialmente Microsoft Edge.
- Dependencia Python principal: `websockets`, usada internamente pelo aplicativo local.

---

## Suporte e Contato

Para duvidas, suporte tecnico ou colaboracoes:

- Matheus Augusto - [matheusaugustooliveira@alunos.utfpr.edu.br](mailto:matheusaugustooliveira@alunos.utfpr.edu.br)

---

## Agradecimentos

Este projeto foi desenvolvido na UTFPR com apoio das instituicoes:

- CNPq
- CAPES
- InfantID
- UTFPR - Campus Pato Branco

---

## Licenca

Distribuicao autorizada conforme os termos do arquivo `LICENSE`.

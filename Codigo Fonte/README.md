# BenaLed - Codigo Fonte

Este diretorio contem o codigo principal do **BenaLed**, software local para desenho em grade 32x32.

A execucao documentada aqui e para Windows. O programa e iniciado por Python, cria servidores locais em `127.0.0.1` e abre a interface no navegador em modo aplicativo.

Este diretorio trata apenas do software local para Windows.

---

## Estrutura

```text
Codigo Fonte/
|-- BenaLed.py
|-- requirements.txt
|-- README.md
`-- app/
    |-- index.html
    |-- admin.html
    |-- app.js
    |-- style.css
    |-- favicon.ico
    |-- gifuct-js.min.js
    `-- Complemento/
        `-- spfc.gif
```

Arquivos principais:

- `BenaLed.py`: aplicacao principal e servidor local.
- `requirements.txt`: dependencias necessarias para rodar pelo codigo fonte.
- `app/index.html`: tela de desenho do usuario.
- `app/admin.html`: tela administrativa.
- `app/app.js`: logica da interface, modelos e importacao de midia.
- `app/style.css`: estilos da interface.
- `app/Complemento/`: arquivos complementares usados pela interface.

---

## Requisitos

- Windows 10 ou Windows 11.
- Python 3.10 ou superior.
- Navegador instalado.
- Permissao local para abrir portas em `127.0.0.1`.

Instale as dependencias com:

```powershell
python -m pip install -r requirements.txt
```

Dependencia atual:

- `websockets>=12.0`

---

## Como Executar

Entre nesta pasta:

```powershell
cd "C:\Users\mathe\Downloads\BenaLed\Codigo Fonte"
```

Execute:

```powershell
python BenaLed.py
```

O BenaLed abre automaticamente no navegador. A porta HTTP e escolhida automaticamente entre as portas disponiveis.

Para iniciar sem abrir o navegador e imprimir a URL local:

```powershell
python BenaLed.py --no-browser
```

---

## Tela Administrativa

Para abrir direto na administracao:

```powershell
python BenaLed.py --admin
```

Tambem e possivel acessar manualmente:

```text
http://127.0.0.1:<porta>/admin
```

Recursos administrativos do software:

- alternar modo de exibicao;
- ativar/desativar modo fila;
- limpar fila;
- pausar ou retomar troca de turno;
- ajustar tempo padrao, minimo, maximo e limite de usuarios.

---

## Execucao com Parametros

| Parametro | Descricao |
|-----------|-----------|
| `--admin` | Abre direto na tela administrativa. |
| `--windowed` | Abre o navegador sem forcar tela cheia. |
| `--no-browser` | Sobe o servidor local sem abrir navegador. |

---

## Fluxo de Uso

1. Execute `python BenaLed.py`.
2. Desenhe na grade ou importe uma imagem, video ou GIF.
3. Use `Cores`, `Modelos`, `Foto/Video` e `Limpar tela` conforme necessario.
4. Acesse `/admin` para controlar fila e politicas do aplicativo, quando necessario.

---

## Observacoes de Desenvolvimento

- A interface web deve permanecer dentro de `app/`, ao lado de `BenaLed.py`.
- O servidor HTTP injeta configuracoes locais usadas pela interface quando roda no desktop.
- O endpoint `/queue-status` fornece o estado da fila para a interface principal.
- O endpoint `/admin` recebe comandos administrativos via `POST`.
- O endpoint `/exit` solicita encerramento do aplicativo.
- Para empacotar, inclua a pasta `app/` junto ao executavel ou como dado do empacotador.

---

## Suporte

Em caso de duvidas, sugestoes ou problemas tecnicos:

- matheusaugustooliveira@alunos.utfpr.edu.br

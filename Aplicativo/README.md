# BenaLed - Aplicativo Windows

Esta pasta e destinada a versao empacotada do **BenaLed** para Windows.

Se a distribuicao recebida incluir `BenaLed.exe`, use o executavel diretamente. Se o executavel ainda nao estiver presente, rode o sistema pelo codigo fonte em `..\Codigo Fonte\BenaLed.py`.

Este aplicativo corresponde apenas ao software local de desenho e administracao para Windows.

---

## Compatibilidade

| Sistema Operacional | Executavel |
|---------------------|------------|
| Windows 10/11       | `BenaLed.exe`, quando disponivel |

Esta documentacao cobre apenas o uso no Windows.

---

## Estrutura Esperada

```text
Aplicativo/
|-- BenaLed.exe      (quando a versao empacotada for distribuida)
|-- README.md
`-- Leia-me.txt
```

---

## Como Inicializar

### Usando o executavel

1. Abra a pasta `Aplicativo`.
2. Execute `BenaLed.exe`.
3. Se o Windows SmartScreen bloquear a abertura, clique em `Mais informacoes` e depois em `Executar assim mesmo`.
4. Aguarde a interface abrir no navegador.

### Sem executavel

Use a versao pelo codigo fonte:

```powershell
cd "..\Codigo Fonte"
python -m pip install -r requirements.txt
python BenaLed.py
```

---

## Como Utilizar

### 1. Desenhar na tela

- Use o mouse ou toque para pintar a grade.
- Clique em `Cores` para escolher modo de pintura, borracha, cor personalizada e desfazer/refazer.
- Clique em `Modelos` para aplicar uma arte pronta.
- Clique em `Foto/Video` para importar midia.
- Clique em `Limpar tela` para apagar o desenho.

### 2. Administrar o sistema

A tela administrativa fica em:

```text
/admin
```

Nela e possivel:

- alternar modo de exibicao;
- ativar/desativar modo fila;
- pausar ou retomar a troca de turno;
- limpar a fila;
- ajustar politicas de tempo e limite de usuarios.

---

## Funcionamento Local

O BenaLed funciona como aplicativo local. A aplicacao desktop mantem rotas internas para abrir a interface principal, consultar status de fila, acessar a administracao e encerrar o programa.

---

## Requisitos Tecnicos

- Windows 10 ou Windows 11.
- Navegador instalado, preferencialmente Microsoft Edge.
- Permissao local para uso de portas em `127.0.0.1`.

Quando estiver usando `BenaLed.exe`, nao e necessario instalar Python manualmente. Quando estiver usando o codigo fonte, instale Python 3.10+ e as dependencias de `requirements.txt`.

---

## Suporte

Em caso de duvidas, sugestoes ou problemas tecnicos:

- matheusaugustooliveira@alunos.utfpr.edu.br

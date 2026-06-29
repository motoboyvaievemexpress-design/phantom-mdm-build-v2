# Instruções de Build e Instalação - PHANTOM MDM TOOL PRO

## 1. Requisitos do Sistema
* Python 3.10 ou superior
* ADB (Android Debug Bridge) instalado e no PATH do Windows

## 2. Instalação de Dependências
Abra o terminal na pasta do projeto e execute:
```bash
pip install -r requirements.txt
```

## 3. Inicializar Banco de Dados e Perfis
Antes de rodar pela primeira vez:
```bash
python init_profiles.py
```

## 4. Gerar Executável (EXE) para Windows
Para criar um único arquivo executável que não abre o console (janela limpa):
```bash
pyinstaller --onefile --windowed --name "PHANTOM_MDM_TOOL_PRO" --add-data "profiles;profiles" --icon="assets/logo.ico" main.py
```
*O executável será gerado na pasta `dist/`.*

## 5. Uso da Ferramenta
1. Execute `PHANTOM_MDM_TOOL_PRO.exe`.
2. Login padrão: **admin** / **1234**.
3. Conecte o celular via USB com **Depuração USB** ativada.
4. Clique em **Atualizar Dispositivos** no Dashboard.
5. Use as abas laterais para aplicar DNS, bloquear apps ou gerenciar logs.

# AlienBot

## Inicio principal

Desde la carpeta del proyecto, ejecuta:

```powershell
python main.py
```

Asistente de escritorio local general con conversación, voz, visión, control de aplicaciones y múltiples motores de inteligencia artificial.

## Instalación (un comando)

Descarga o clona el repositorio y ejecuta, desde su carpeta:

| Sistema | Comando |
|---|---|
| Linux / macOS | `./install.sh` |
| Windows (PowerShell) | `powershell -ExecutionPolicy Bypass -File install.ps1` |

También sirven el doble clic en `instalar_mac.command` y `instalar_windows.bat`.

- Se puede repetir sin romper nada. No usa `sudo` ni pide permisos de administrador.
- Opciones: `--sin-agentes` / `-SinAgentes` (solo el avatar) y `--solo-agentes` / `-SoloAgentes`.
- Requiere Python 3.11–3.13 (en Windows y macOS con Homebrew lo instala si falta). El detalle queda en `instalacion.log`.

## Agentes de terminal (opcionales)

El instalador revisa si ya existen y, si faltan, los instala en tu usuario (`~/.local/bin` o `~/.npm-global/bin`).
Un fallo en un agente no detiene la instalación del avatar. **El inicio de sesión es manual**; el instalador no pide ni guarda credenciales.

| Agente | Comando | Instalación usada | Inicio de sesión | Fuente |
|---|---|---|---|---|
| Antigravity CLI | `agy` | script oficial `https://antigravity.google/cli/install.sh` (Windows: `install.ps1`) → `~/.local/bin/agy` | `agy` | https://antigravity.google/docs |
| Codex CLI | `codex` | `npm install -g @openai/codex` (Node.js 22+) | `codex login` | https://github.com/openai/codex |
| Claude Code | `claude` | script oficial `https://claude.ai/install.sh` (Windows: `install.ps1`) | `claude` | https://docs.claude.com/en/docs/claude-code/setup |
| GitHub Copilot CLI | `copilot` | `npm install -g @github/copilot` (Node.js 22+) | `copilot` y luego `/login` | https://docs.github.com/en/copilot/how-tos/set-up/install-copilot-cli |
| opencode | `opencode` | **instalar manualmente** | `opencode auth login` | https://opencode.ai/docs |

Notas:
- Los comandos se contrastaron con una búsqueda web el 2026-12-07, no abriendo cada página de documentación. Conviene confirmarlos antes de publicar.
- opencode no se instala automáticamente: las fuentes consultadas se contradicen (script `install` frente a `v2/install`, paquete `opencode-ai` frente a `@opencode/cli`). Sigue la documentación oficial.
- Si falta Node.js 22+, Codex y Copilot se omiten y el instalador indica dónde conseguirlo (https://nodejs.org).
- El PATH se completa una sola vez en `~/.profile`, `~/.zshrc` o `~/.bashrc` (si existen) y en fish si está instalado. En Windows se refresca para la sesión del instalador.

## Funciones disponibles

- Conversación general y asistencia técnica.
- Escucha y síntesis de voz.
- Adjuntos, visión de pantalla y control básico de Windows.
- Selección entre varios motores de IA y modelos locales o remotos.

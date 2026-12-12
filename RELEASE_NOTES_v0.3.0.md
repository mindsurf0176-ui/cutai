**EditStyle** brings CutAI’s editing styles to the tools you already use. Keep pacing, captions, motion and audio choices in one portable `EDITSTYLE.md` file.

[한국어 가이드](https://github.com/mindsurf0176/editstyle/blob/v0.3.0/README.md) · [English guide](https://github.com/mindsurf0176/editstyle/blob/v0.3.0/README.en.md)

## Choose a download

| File | Use it for |
| --- | --- |
| [editstyle-skill.zip](https://github.com/mindsurf0176/editstyle/releases/download/v0.3.0/editstyle-skill.zip) | Unzip and copy the enclosed `editstyle/` folder into your agent’s skills directory. Includes all 11 presets. |
| `editstyle-0.3.0-py3-none-any.whl` | Install the CLI in a Python 3.10+ virtual environment. |
| `editstyle-0.3.0.tar.gz` | Build the Python package from source. |
| `SHA256SUMS` | Verify the three files above with `shasum -a 256 -c SHA256SUMS`. |

## Try a two-second reaction shot

From the folder containing the downloaded wheel, run

```sh
python -m pip install ./editstyle-0.3.0-py3-none-any.whl
editstyle plan-effects muhan-sangsa-reaction --start-sec 12 --end-sec 14
```

This prints a proposal for a 112% punch-in and a 1.10-second caption. It needs no video, API key or editor.

## Changes since CutAI v0.2.0

- Save personal styles, export the original Markdown and generate a project brief.
- Draft observations from up to 120 seconds of local footage with FFmpeg and ffprobe. Review possible cuts, pauses and loudness before turning them into rules.
- Validate structured profiles and plan effects in frames or seconds, including Montic and OpenFilm timelines.
- Search styles and plan edits with 10 read-only MCP tools. Install the optional MCP dependencies with `python -m pip install './editstyle-0.3.0-py3-none-any.whl[mcp]'`.

**Upgrading from CutAI** — The package and CLI are now named `editstyle`. Update your scripts and MCP configuration to use `editstyle` and `editstyle-mcp`. The legacy standalone editor is preserved in the repository. Timeline changes require a separately connected editing tool and your approval.

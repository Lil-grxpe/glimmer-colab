# Glimmer sur Colab gratuit (T4) + OpenCode

- Modèle : `AtomicChat/Muse-Glimmer-1.5-30B-Uncensored-GGUF` → `IQ3_S` (12,52 Go)
- Runtime : session Colab `glimmer` (T4 16 Go), llama.cpp précompilé b13774 (CUDA 12.8)
- Serveur : `127.0.0.1:9931` **local** grâce au tunnel SSH du CLI Colab → `llama-server` sur la VM
- Contexte : 131 072 tokens ; alias modèle : `glimmer` ; clé d'API : `colab-glimmer`
- OpenCode : provider `colab-glimmer`, modèle `colab-glimmer/glimmer` (variantes `#low` `#medium` `#high` `#xhigh`, défaut `low`)
- Performances T4 : ~8 tok/s en génération, ~250 tok/s en prompt (le 1er appel est plus lent)

## Démarrage (session Colab fraîche)

```sh
export PYTHON_KEYRING_BACKEND=keyring.backends.fail.Keyring
colab new -s glimmer --gpu T4
colab exec -s glimmer --timeout 900 -f ~/Projets/glimmer-colab/bootstrap_remote.py
~/Projets/glimmer-colab/tunnel.sh start
```

## Quotidien

```sh
~/Projets/glimmer-colab/tunnel.sh status   # tunnel local actif ?
colab status -s glimmer                     # VM Colab
opencode run --model colab-glimmer/glimmer "Bonjour"
```

Dans le TUI OpenCode : `/models` → `colab-glimmer/glimmer`.

## Arrêt

```sh
~/Projets/glimmer-colab/tunnel.sh stop
colab stop -s glimmer
```

## Notes

- Session Colab gratuite : ~12 h max, peut être coupée/reprenne ; après reset relancer les 3 commandes ci-dessus.
- `hf download` + démarrage prennent ~3–4 min (dont ~2,5 min de chargement GPU).
- Le drafter DFlash-2 (`dflash-Muse-Glimmer-1.5-30B-Q4_0.gguf`, 1,57 Go) est optionnel :
  ajouter `-md /content/glimmer/dflash-...Q4_0.gguf --spec-type draft-dflash2 --spec-draft-n-max 15`
  (12,6 + 1,6 ≈ 14,2 Go sur 15 Go de VRAM, ça peut passer ou OOM).
- `glimmer_colab.ipynb` : version notebook (non utilisée par le flux CLI).

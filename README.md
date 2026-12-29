# Gemma 4 26B Heretic sur Colab gratuit (T4) + OpenCode

- Modèle : `mradermacher/gemma-4-26B-A4B-it-ultra-uncensored-heretic-i1-GGUF` → `gemma-4-26B-A4B-it-ultra-uncensored-heretic.i1-IQ3_S.gguf` (12,22 Go, MoE 26B total / 4B actifs, abliteration Heretic/ARA de `llmfan46/...-ultra-uncensored-heretic`)
- Runtime : session Colab `glimmer` (T4 16 Go), llama.cpp précompilé b13774 (CUDA 12.8)
- Serveur : `127.0.0.1:9931` **local** grâce au tunnel SSH du CLI Colab → `llama-server` sur la VM
- Contexte : 65 536 tokens (KV q8_0) ; alias modèle : `gemma-4-26b` ; clé d'API : `colab-gemma`
- OpenCode : provider `colab-gemma`, modèle `colab-gemma/gemma-4-26b` (variantes `#fast` sans thinking par défaut, `#think` avec thinking)
- Performances T4 mesurées : ~41 tok/s en génération, ~35–145 tok/s en prompt ; VRAM ~13,0/15,4 Go
- Déréglage : modèle non censuré (Heretic, refus annoncés 3/100 vs 100/100 pour le stock), répond aux demandes offensives explicites.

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
opencode run --model colab-gemma/gemma-4-26b "Bonjour"
```

Dans le TUI OpenCode : `/models` → `colab-gemma/gemma-4-26b`.

## Arrêt

```sh
~/Projets/glimmer-colab/tunnel.sh stop
colab stop -s glimmer
```

## Notes

- Session Colab gratuite : ~12 h max, peut être coupée/reprenne ; après reset relancer les 3 commandes ci-dessus.
- `hf download` + démarrage prennent ~3–4 min (dont ~1,7 min de chargement GPU).
- Contexte 65 536 validé à ~13,0/15,4 Go de VRAM ; au-delà, réduire le contexte ou passer en `i1-IQ3_XXS` (11,33 Go).
- Thinking : désactivé par défaut (`enable_thinking: false`). La variante `#think` l'active mais Gemma 4 est ~10× plus lent dans ce mode.
- Outils : en mode rapide, le modèle peut répondre en texte au lieu d'appeler l'outil si la consigne est ambiguë ; demander explicitement l'appel d'outil si besoin.
- Anciens modèles : stock `gemma-4-26B-A4B-it-UD-IQ3_S.gguf` dans `/content/gemma/` et Muse Glimmer 1.5 30B (sauvegarde config `~/.config/opencode/opencode.json.bak-glimmer-t4`, historique git du projet).
- `glimmer_colab.ipynb` : version notebook (non utilisée par le flux CLI).

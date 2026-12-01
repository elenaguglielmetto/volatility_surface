# Valutazione architetture v1: verifica di equivalenza (prima del run)

- Dataset v2.1 invariato: sì.
- Ancore di riferimento (testo, 75): assenti dalle fonti dirette 0, dal corpus RAG/KAG 0, dal contesto CAG 0.
- Strumento T1 identico in tutti gli spazi: sì; regole comuni identiche: sì; documentazione strumento identica: sì.
- Frammenti di risposte di riferimento, ID interni: nessuno.

## Limiti non uguagliabili

- Isolamento per istruzione (non imposto): verificato a posteriori su log e dichiarazioni.
- direct può vedere le figure dei PDF; rag/cag/kag solo testo dal LaTeX.
- Esecutore: sottoagenti Claude della sessione (model='opus' per tutti); versione esatta non verificabile; nessun contatore di cache: per CAG l'uso della cache del provider NON è verificabile.
- KAG: struttura del grafo derivata dalle schede curate (vantaggio di instradamento); in modalità paper restituisce solo testo verbatim delle fonti e metadati.
- RAG: glossario IT->EN scritto conoscendo le domande (possibile bias ottimistico sul recupero iniziale).
- Un run per architettura; incertezza stimata per bootstrap sulle domande; il pilota fornisce una seconda esecuzione per direct e rag su 10 domande.

**Problemi bloccanti:** nessuno.

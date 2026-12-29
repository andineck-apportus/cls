-- Einladung: ein Code je Person. Gespeichert ist nur sein Fingerabdruck, dazu die Rolle und eine Nummer, nie ein Name.
CREATE TABLE einladung (
  id INTEGER PRIMARY KEY,
  code_hash TEXT NOT NULL UNIQUE,
  rolle TEXT NOT NULL,
  nummer INTEGER NOT NULL,
  erstellt TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ','now')),
  gesperrt INTEGER NOT NULL DEFAULT 0,
  UNIQUE (rolle, nummer)
);
CREATE TABLE rueckmeldung (
  id INTEGER PRIMARY KEY,
  einladung INTEGER NOT NULL REFERENCES einladung(id),
  kennung TEXT NOT NULL,                 -- vom Gerät vergeben, damit nochmaliges Senden nichts doppelt speichert
  seite TEXT NOT NULL,
  titel TEXT NOT NULL,
  zitat TEXT NOT NULL DEFAULT '',        -- die angetippte Stelle; leer: ganze Seite
  art TEXT NOT NULL DEFAULT '',          -- falsch, stoert, fehlt, gut oder leer
  text TEXT NOT NULL,
  erstellt TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ','now')),
  stand TEXT NOT NULL DEFAULT 'neu',     -- neu, uebernommen, teilweise, nicht
  antwort TEXT NOT NULL DEFAULT '',
  bearbeitet TEXT,
  UNIQUE (einladung, kennung)
);
CREATE INDEX rueckmeldung_stand ON rueckmeldung (stand, id);

-- AUTOINCREMENT vergibt eine Nummer nie zweimal, auch nicht nach dem Löschen. Sonst könnte eine Antwort bei der falschen Rückmeldung landen.
CREATE TABLE rueckmeldung_neu (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  einladung INTEGER NOT NULL REFERENCES einladung(id),
  kennung TEXT NOT NULL,
  seite TEXT NOT NULL,
  titel TEXT NOT NULL,
  zitat TEXT NOT NULL DEFAULT '',
  art TEXT NOT NULL DEFAULT '',
  text TEXT NOT NULL,
  erstellt TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ','now')),
  stand TEXT NOT NULL DEFAULT 'neu',
  antwort TEXT NOT NULL DEFAULT '',
  bearbeitet TEXT,
  UNIQUE (einladung, kennung)
);
INSERT INTO rueckmeldung_neu (id, einladung, kennung, seite, titel, zitat, art, text, erstellt, stand, antwort, bearbeitet)
  SELECT id, einladung, kennung, seite, titel, zitat, art, text, erstellt, stand, antwort, bearbeitet FROM rueckmeldung;
DROP TABLE rueckmeldung;
ALTER TABLE rueckmeldung_neu RENAME TO rueckmeldung;
CREATE INDEX rueckmeldung_stand ON rueckmeldung (stand, id);

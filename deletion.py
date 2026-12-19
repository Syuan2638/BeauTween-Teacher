"""Safe deletion and archival; historical records remain intact."""
import database as db

def init():
    with db.connect() as c:
        c.execute('CREATE TABLE IF NOT EXISTS archived_items (id TEXT PRIMARY KEY REFERENCES wardrobe_items(id))')
        c.execute('CREATE TABLE IF NOT EXISTS archived_outfits (id INTEGER PRIMARY KEY REFERENCES outfits(id))')

def remove(kind, ident):
    with db.connect() as c:
        c.execute('BEGIN IMMEDIATE')
        before=c.execute('SELECT * FROM wear_logs ORDER BY id').fetchall()
        if kind=='item':
            related=[r[0] for r in c.execute('SELECT outfit_id FROM outfit_items WHERE item_id=?',(ident,))]
            if related:
                c.execute('INSERT OR IGNORE INTO archived_items VALUES(?)',(ident,))
                c.executemany('INSERT OR IGNORE INTO archived_outfits VALUES(?)',[(i,) for i in related])
            else:c.execute('DELETE FROM wardrobe_items WHERE id=?',(ident,))
        elif kind=='look':
            if c.execute('SELECT 1 FROM wear_logs WHERE outfit_id=?',(ident,)).fetchone():
                c.execute('INSERT OR IGNORE INTO archived_outfits VALUES(?)',(ident,))
            else:
                c.execute('DELETE FROM archived_outfits WHERE id=?',(ident,))
                c.execute('DELETE FROM outfit_items WHERE outfit_id=?',(ident,))
                c.execute('DELETE FROM outfits WHERE id=?',(ident,))
        else:raise ValueError('未知類型')
        assert before==c.execute('SELECT * FROM wear_logs ORDER BY id').fetchall()
        assert not c.execute('PRAGMA foreign_key_check').fetchall()

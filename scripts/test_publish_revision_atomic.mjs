import assert from "node:assert/strict";
import { DatabaseSync } from "node:sqlite";
import { bumpPublishRevision } from "../functions/_shared/site-settings.js";

// Exercise the production SQL against private, in-memory SQLite. D1 batches are
// transactions; the adapter deliberately yields before each batch to model overlapping callers.
const storage = new DatabaseSync(":memory:");
storage.exec("CREATE TABLE site_state(key TEXT PRIMARY KEY,value TEXT NOT NULL DEFAULT '',updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)");
function prepared(sql, args = []) {
  return {
    bind(...values) { return prepared(sql, values); },
    async first() { return storage.prepare(sql).get(...args) || null; },
    execute() { return {results:storage.prepare(sql).all(...args)}; },
  };
}
const db = {
  prepare: prepared,
  async batch(statements) {
    await Promise.resolve();
    storage.exec("BEGIN");
    try {
      const results = statements.map(s => s.execute());
      storage.exec("COMMIT");
      return results;
    } catch (error) {
      storage.exec("ROLLBACK");
      throw error;
    }
  },
};
const read = key => storage.prepare("SELECT value FROM site_state WHERE key=?").get(key)?.value;
const seed = value => storage.prepare("INSERT OR REPLACE INTO site_state(key,value) VALUES('publish_revision',?)").run(value);
const timestamp = () => read("publish_requested_at");

try {
  const first = await bumpPublishRevision(db);
  assert.equal(first.revision, 1, "first ever publish starts at one");
  assert.equal(timestamp(), first.requestedAt);
  seed("0");
  assert.equal((await bumpPublishRevision(db)).revision, 1, "explicit zero is valid");
  seed("1103");
  const saved = await Promise.all(Array.from({length:8}, () => bumpPublishRevision(db)));
  assert.deepEqual(saved.map(r => r.revision).sort((a,b) => a-b),
    [1104,1105,1106,1107,1108,1109,1110,1111], "each overlapping publisher receives its own revision");
  assert.equal(read("publish_revision"), "1111");
  assert.equal(timestamp(), saved.find(r => r.revision === 1111).requestedAt);

  seed(String(Number.MAX_SAFE_INTEGER - 1));
  assert.equal((await bumpPublishRevision(db)).revision, Number.MAX_SAFE_INTEGER);
  for (const bad of [String(Number.MAX_SAFE_INTEGER), "9007199254740992", "99999999999999999999999", "", " ", "NaN", "-1", "3.2", "1e2", "01", "+1"]) {
    seed(bad);
    storage.prepare("UPDATE site_state SET value='unchanged' WHERE key='publish_requested_at'").run();
    await assert.rejects(() => bumpPublishRevision(db), undefined, "must reject invalid/exhausted revision " + bad);
    assert.equal(read("publish_revision"), bad);
    assert.equal(timestamp(), "unchanged", "failed transaction must not publish a timestamp");
  }

  const installBrand = (value) => db.prepare("INSERT OR REPLACE INTO site_state(key,value) VALUES('brand_config',?)").bind(value);
  seed("9007199254740992");
  await assert.rejects(() => bumpPublishRevision(db, [installBrand("must roll back")]));
  assert.equal(read("brand_config"), undefined);
  seed("1103");
  const [brand, regular] = await Promise.all([
    bumpPublishRevision(db, [installBrand("approved")]), bumpPublishRevision(db),
  ]);
  assert.deepEqual([brand.revision, regular.revision], [1104,1105]);
  assert.equal(read("brand_config"), "approved");

  // Prove both changes roll back even if the second statement fails.
  seed("100");
  storage.prepare("UPDATE site_state SET value='unchanged' WHERE key='publish_requested_at'").run();
  storage.exec("CREATE TRIGGER block_stamp BEFORE UPDATE ON site_state WHEN NEW.key='publish_requested_at' BEGIN SELECT RAISE(ABORT,'fixture clock failure'); END;");
  await assert.rejects(() => bumpPublishRevision(db), /fixture clock failure/);
  assert.equal(read("publish_revision"), "100");
  assert.equal(timestamp(), "unchanged");
} finally {
  storage.close();
}
console.log("XUYI_PUBLISH_REVISION_ATOMIC_PASSED");

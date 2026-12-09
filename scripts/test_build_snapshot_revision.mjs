import assert from "node:assert/strict";
import { onRequestGet } from "../functions/api/build-snapshot.js";
const token = "synthetic-test-not-a-credential";
const missing = Symbol("missing");

async function snapshot(raw) {
  const env = {
    XUYI_PUBLISH_TOKEN: token,
    XUYI_DB: {
      prepare(sql) {
        assert.match(sql, /^SELECT /);
        return {
          async all() {
            return {
              results: sql.includes("FROM site_state") && raw !== missing
                ? [{key:"publish_revision",value:raw}]
                : [],
            };
          },
        };
      },
    },
  };
  const request = new Request("https://example.test/api/build-snapshot", {
    headers:{authorization:"Bearer "+token},
  });
  return onRequestGet({request,env});
}
const realFetch = globalThis.fetch;
globalThis.fetch = async () => { throw Error("No network during fixture"); };
try {
  for (const bad of [missing,null,"",true,-1,"-1","1.5","1e2","9007199254740992"]) {
    const response = await snapshot(bad);
    assert.equal(response.status,503,"invalid revision must not yield a snapshot");
    assert.deepEqual(await response.json(), {error:"XUYI build snapshot unavailable"});
  }
  for (const input of [0, "0", "1103", 1103]) {
    const response = await snapshot(input);
    assert.equal(response.status, 200);
    assert.equal((await response.json()).publishRevision, Number(input));
  }
} finally {
  globalThis.fetch = realFetch;
}
console.log("XUYI_BUILD_SNAPSHOT_REVISION_PASSED");
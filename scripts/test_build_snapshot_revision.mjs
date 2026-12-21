import assert from "node:assert/strict";
import { onRequestGet } from "../functions/api/build-snapshot.js";
import {onRequestGet as getState} from "../functions/api/publish-state.js";
import {spawnSync} from "node:child_process";
import {readFileSync} from "node:fs";
const token = "synthetic-test-not-a-credential";
const missing = Symbol("missing");

async function snapshot(raw, fixture = {}, endpoint = onRequestGet) {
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
                : (Object.entries(fixture).find(([table])=>sql.includes("FROM "+table+" "))?.[1] ?? []),
            };
          },
        };
      },
    },
  };
  const request = new Request("https://example.test/api/build-snapshot", {
    headers:{authorization:"Bearer "+token},
  });
  return endpoint({request,env});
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
  // Synthetic calls use both actual endpoints, without a real DB or network.
  for (const raw of [missing, null, "", true, -1, "-1", "1.5", "1e2", "01", "9007199254740992"]) {
    assert.equal((await snapshot(raw, {}, getState)).status, 503);
  }
  for (const raw of [0, "0", "1108", "9007199254740991"]) {
    const state=await snapshot(raw, {}, getState);
    assert.equal(state.status,200);
    assert.equal((await state.json()).publishRevision,Number(raw));
  }
  const cli=(mode,obj,env={})=>spawnSync(process.execPath,["scripts/read_release_revision.mjs",mode],{
    encoding:"utf8",input:JSON.stringify(obj),env:{...process.env,GITHUB_SHA:"fixture-sha",XUYI_PUBLISH_REVISION:"0",...env}
  });
  const meta={pagesProject:"xuyi-drinkware-site",sourceRevision:"fixture-sha"};
  for (const invalid of [{}, {publishRevision:null}, {publishRevision:false}, {publishRevision:"0"},
                         {publishRevision:-1}, {publishRevision:1.5}, {publishRevision:2**53}]) {
    assert.notEqual(cli("read",invalid).status,0);
    assert.notEqual(cli("verify-live",{...meta,...invalid}).status,0);
  }
  for (const n of [0,1108,Number.MAX_SAFE_INTEGER]) {
    assert.equal(cli("read",{publishRevision:n}).stdout,String(n));
    assert.equal(cli("verify-live",{...meta,publishRevision:n}).status,0);
  }
  assert.notEqual(cli("verify-live",{...meta,publishRevision:0},{XUYI_PUBLISH_REVISION:"1"}).status,0);
  assert.notEqual(cli("verify-live",{...meta,publishRevision:0},{XUYI_PUBLISH_REVISION:""}).status,0);
  assert.notEqual(cli("verify-live",{...meta,publishRevision:1,sourceRevision:"other"}).status,0);
  assert.notEqual(cli("verify-live",{...meta,publishRevision:1},{GITHUB_SHA:""}).status,0);
  assert.notEqual(cli("verify-live",{pagesProject:meta.pagesProject,publishRevision:1}).status,0);
  assert.notEqual(cli("verify-live",{sourceRevision:meta.sourceRevision,publishRevision:1}).status,0);
  assert.notEqual(cli("verify-live",{...meta,publishRevision:1,pagesProject:"other"}).status,0);
  const workflow=readFileSync(".github/workflows/publish-xuyi.yml","utf8");
  assert.equal((workflow.match(/node scripts\/read_release_revision\.mjs read\b/g)||[]).length,4);
  assert.equal((workflow.match(/node scripts\/read_release_revision\.mjs verify-live/g)||[]).length,2);
  const blog={slug:"proof",status:"published",content_json:'{"title":"Proof"}'};
  const product={model:"501",content_json:'{"description":"Proof"}'};
  const catalog={model:"501",catalog_json:'{"slug":"model-501"}',sort_order:10};
  const records={xuyi_blog_posts:[blog],xuyi_product_content:[product],xuyi_product_catalog:[catalog]};
  const liveLike=await snapshot(1103,records);
  assert.equal(liveLike.status,200);
  const good=await liveLike.json();
  assert.deepEqual(good.products,[{model:"501",content:{description:"Proof"}}]);
  assert.equal(good.catalogProducts[0].catalog.slug,"model-501");
  assert.equal(good.blogPosts[0].slug,"proof");
  for(const [table,field,row] of [
    ["xuyi_blog_posts","content_json",blog],
    ["xuyi_product_content","content_json",product],
    ["xuyi_product_catalog","catalog_json",catalog],
  ]){
    for(const invalid of ["","{","null","[]","true",42]){
      const res=await snapshot(1103,{...records,[table]:[{...row,[field]:invalid}]});
      assert.equal(res.status,503,table+" must reject invalid published content");
      assert.deepEqual(await res.json(),{error:"XUYI build snapshot unavailable"});
    }
  }
} finally {
  globalThis.fetch = realFetch;
}
console.log("XUYI_BUILD_SNAPSHOT_REVISION_PASSED");
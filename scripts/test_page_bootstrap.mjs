import assert from "node:assert/strict";
import {bootstrapEmptyPageCatalog,bootstrapPageRoutes} from "../functions/_shared/page-bootstrap.js";
import {readPageRows} from "../functions/_shared/page-repository.js";

const rows=new Map();
const state=new Map();
const db={
  prepare(sql){
    return {
      bind(...args){
        return {
          async run(){
            if(sql.includes("INSERT OR IGNORE INTO site_pages")){
              const route=args[0];
              if(rows.has(route)) return {meta:{changes:0}};
              rows.set(route,{route,label:args[1],seo_title:args[2],meta_description:args[3],robots:args[4],sitemap_enabled:args[5]});
              return {meta:{changes:1}};
            }
            if(sql.includes("CREATE TABLE")) return {meta:{changes:0}};
            return {meta:{changes:1}};
          },
          async all(){return {results:[...rows.values()]};},
          async first(){return {value:state.get(args[0])};}
        };
      },
      async run(){return {meta:{changes:0}};},
      async all(){return {results:[...rows.values()]};},
      async first(){return {value:state.get("publish_revision")};}
    };
  },
  async batch(statements){return Promise.all(statements.map(statement=>statement.run()));}
};

const first=await bootstrapEmptyPageCatalog(db);
assert.ok(first.inserted>0,"empty D1 receives first-install defaults");
const about=rows.get("/about/");
assert.equal(about.label,"About");
const stored=await readPageRows(db);
assert.equal(stored.length,first.inserted,"read path returns the D1 rows it just bootstrapped");

rows.set("/about/",{...about,label:"Manual About Label"});
const second=await bootstrapEmptyPageCatalog(db);
assert.equal(second.inserted,0,"non-empty D1 is never bootstrapped again");
assert.equal(rows.get("/about/").label,"Manual About Label","manual D1 value is preserved");
assert.ok(bootstrapPageRoutes().has("/products/"),"bootstrap routes remain an explicit validation boundary");
console.log("XUYI_PAGE_REPOSITORY_BOOTSTRAP_TEST_PASSED",stored.length,"initial rows");



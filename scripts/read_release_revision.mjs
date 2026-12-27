// Read one verified counter from a build/scheduler JSON response, or verify live metadata.
import {readFileSync} from "node:fs";
import {readPublishRevision} from "../functions/_shared/publish-revision.js";

const mode=process.argv[2];
const value=JSON.parse(readFileSync(0, "utf8"));
if (!Number.isSafeInteger(value?.publishRevision) || value.publishRevision < 0) {
  throw Error("Missing or invalid XUYI JSON publishRevision");
}
if (mode === "read") {
  process.stdout.write(String(value.publishRevision));
} else if (mode === "verify-live") {
  const floor=readPublishRevision(process.env.XUYI_PUBLISH_REVISION);
  if (!process.env.GITHUB_SHA || value.sourceRevision !== process.env.GITHUB_SHA ||
      value.pagesProject !== "xuyi-drinkware-site" || value.publishRevision < floor) {
    throw Error("XUYI live release identity or revision mismatch");
  }
} else {
  throw Error("Expected read or verify-live");
}

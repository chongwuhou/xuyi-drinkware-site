// D1 stores this counter as text; build clients receive an explicit safe integer.
export function readPublishRevision(value){
  const raw=(typeof value==="string"||typeof value==="number")?String(value).trim():"";
  if(!/^(0|[1-9][0-9]*)$/.test(raw))throw new Error("Invalid XUYI publish_revision");
  const revision=Number(raw);
  if(!Number.isSafeInteger(revision))throw new Error("Invalid XUYI publish_revision");
  return revision;
}

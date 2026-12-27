export async function solver(bytes) {
  const {
    instance: { exports: api },
  } = await WebAssembly.instantiate(bytes);
  const encoder = new TextEncoder(),
    decoder = new TextDecoder();
  return (model) => {
    const buffer = encoder.encode(JSON.stringify(model));
    if (buffer.length > 1048576) return { error: "size" };
    const offset = api.reserve(buffer.length);
    new Uint8Array(api.memory.buffer, offset, buffer.length).set(buffer);
    const length = api.run();
    return JSON.parse(
      decoder.decode(new Uint8Array(api.memory.buffer, api.output(), length)),
    );
  };
}

export type ClientOptions = {
  region: string;
};

export function createDocumentClient(options: ClientOptions) {
  return { region: options.region };
}

"""The corpus producer: catalog rows in, tokenized corpus out. It
fetches each accession the rows name, cleans and tokenizes the
documents, and publishes the corpus parts and manifest to the bucket
corpus/schema.json names. The schema is the only shared contract."""

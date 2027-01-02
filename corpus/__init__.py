"""The filing corpus: producer, schema, and consumer as separated
surfaces. The producer builds the tokenized corpus and publishes it;
the consumer reads it back. The only shared contract between them
is corpus/schema.json."""

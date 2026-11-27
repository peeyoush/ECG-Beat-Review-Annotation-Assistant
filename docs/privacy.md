# Privacy and retention

The API does not log uploaded signal samples, annotation file contents or patient data. Original upload bytes are read for parsing and are not retained. The processed 360 Hz signal is stored compressed in PostgreSQL together with beat and review metadata. Records expire after 168 hours (7 days); cleanup runs periodically and opportunistically on database-backed requests. Explicit DELETE removes the record and associated beat rows. Do not upload identifiable real patient records for public demonstrations unless you have the necessary authorization and safeguards.

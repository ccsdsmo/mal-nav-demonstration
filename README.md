# mal-nav-demonstration

The goal here is to represent a OMM data message in MAL and show how schema could be generated.

## How it works
1. Represent the data message in MAL tables
   1. Read CCSDS 502.0-B-3, section 4
   2. Translate the tables into MAL datatype tables (see below)
2. Represent the data message in MAL formal language (= XML documents). There is currently no tool to do it, so it's a manual process.
3. Run the tool to generate the XSD schema. The XSD schema depends on the MAL XSD schema, so one is needed:
```bash
./mal2xsd.py --pretty \
             --dependencies "urn:ccsds:schema:mo:malxml:2:mal:3 mo-malxml-2-mal-3.xsd" \
             --output xsd/mo-malxml-2-nav-1.xsd \
             mal/nav-omm.xml
```

### Notes
1. NAV descriptions sometimes define a keyword as `SEMI_MAJOR_AXIS or MEAN_MOTION`. MAL cannot do that so we created 2 subsequent fields instead, with a comment saying « one or the other » 
2. NAV fields can be optional, mandatory or conditional. In MAL it is either nullable=true (=optional) or nullable=false (=mandatory). Conditional is nullable=true with conditions in the comments

## MAL Tables
<img width="1917" height="933" alt="image" src="https://github.com/user-attachments/assets/665151e8-7bb5-4548-91be-411736e97927" />
<img width="1828" height="840" alt="image" src="https://github.com/user-attachments/assets/0c99ce82-76ef-4b34-b0ec-c929fd92c6d9" />
<img width="1801" height="978" alt="image" src="https://github.com/user-attachments/assets/2a5f39c4-630a-402b-b6b3-cce65700680d" />

## mal2xsd.py manual

```
usage: mal2xsd [-h] [-o OUTPUT] [-d [DEPENDENCIES ...]] [--pretty] INPUT

Translates a MAL XML definition to XSD schema, compliants with the XML encoding v2

positional arguments:
  INPUT                 MAL definition input file

optional arguments:
  -h, --help            show this help message and exit
  -o OUTPUT, --output OUTPUT
                        output filename
  -d [DEPENDENCIES ...], --dependencies [DEPENDENCIES ...]
                        dependencies in the form 'namespace location'. For instance 'urn:ccsds:schema:mo:malxml:2:mal:3 mo-
                        malxml-2-mal-3.xsd'
  --pretty              if set, indent the output
```

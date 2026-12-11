# mal-nav-demonstration
 
1. Represent the data message in MAL tables
   1. Read CCSDS 502.0-B-3, section 4
   2. Translate the tables into MAL datatype tables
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


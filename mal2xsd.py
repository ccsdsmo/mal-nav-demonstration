#! /usr/bin/env python3

import xml.etree.ElementTree as ET

def xml_to_xsd(xml_string, dependencies=[]):
    # Parser le XML
    root = ET.fromstring(xml_string.encode('utf-8'))
    ns = {'mal': "http://www.ccsds.org/schema/ServiceSchema-v003"}

    """
    <mal:specification xmlns:mal="http://www.ccsds.org/schema/ServiceSchema-v003"
                       xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">
        <mal:area name="NAV" number="1000" version="1">
            <mal:dataTypes>
                <mal:attribute />
                <mal:composite />
                <mal:fondamental />
                <mal:enumeration />
            ...
    """
    area = root.find("./mal:area", ns).get("name").lower()
    version = root.find("./mal:area", ns).get("version")

    # Create the root element
    output_root = ET.Element('xs:schema', {'xmlns:xs': "http://www.w3.org/2001/XMLSchema",
                                           'xmlns:xsi': "http://www.w3.org/2001/XMLSchema-instance",
                                           'elementFormDefault': "qualified"
                                            })
    output_root.set('xmlns:malxml', "urn:ccsds:schema:mo:malxml:2:mal:3")
    if area != 'mal':
        output_root.set(f'xmlns:{area}xml', f"urn:ccsds:schema:mo:malxml:2:{area}:{version}")
    output_root.set('targetNamespace', f"urn:ccsds:schema:mo:malxml:2:{area}:{version}",)

    # import MAL (at least).
    # FIXME:  This is not generic
    #if area != 'mal':
    #    output_root.append(ET.Element('xs:import', {'namespace': "urn:ccsds:schema:mo:malxml:2:mal:3",
    #                                                'schemaLocation': "mo-malxml-2-mal-3.xsd"
    #                                               })
    #                                            )
    for d in dependencies:
        namespace, location = d.split(' ')
        output_root.append(ET.Element('xs:import', {'namespace': namespace,
                                                    'schemaLocation': location
                                                   })
                                                )
    
    # get the datatypes and translate them
    datatypes = root.find("./mal:area/mal:dataTypes", ns)

    enumerations = datatypes.findall('mal:enumeration', ns)
    for dt in enumerations:
        node = translate_enumeration(dt, ns)
        output_root.append(node)
        for n in make_other_nodes(node, area):
            output_root.append(n)
    composites = datatypes.findall('mal:composite', ns)
    for dt in composites:
        node = translate_composite(dt, ns)
        output_root.append(node)
        for n in make_other_nodes(node, area):
            output_root.append(n)
    return ET.ElementTree(output_root)
    

def make_other_nodes(node, area):
    name = node.get('name')
    element_node = ET.Element('xs:element', {'name': name, 'type': f"{area}xml:{name}"})
    """
    <xs:complexType name="OMM_SegmentList">
      <xs:extension base="malxml:Element">
        <xs:sequence>
          <xs:element name="item" type="navxml:OMM_Segment" minOccurs="0" maxOccurs="unbounded" nillable="false"/>
        </xs:sequence>
      </xs:extension>
    </xs:complexType>
    """
    list_node = ET.Element('xs:complexType', {'name': f"{name}List"})
    listcontent_node = ET.Element('xs:complexContent')
    listextension_node = ET.Element('xs:extension', {'base': "malxml:Element"})
    listsequence_node = ET.Element('xs:sequence')
    listitem_node = ET.Element('xs:element', {'name': "item",
                                             'type': f"{area}xml:{name}",
                                             'minOccurs':"0",
                                             'maxOccurs':"unbounded",
                                             'nillable':"false"})
    listsequence_node.append(listitem_node)
    listextension_node.append(listsequence_node)
    listcontent_node.append(listextension_node)
    list_node.append(listcontent_node)
    elementlist_node = ET.Element('xs:element', {'name': f"{name}List", 'type': f"{area}xml:{name}List"})
    return element_node, list_node, elementlist_node
    

    return 
    
def translate_enumeration(datatype, ns):
    pass

def translate_composite(datatype, ns):
    # parse the datatype
    name = datatype.get('name')
    extension_node = datatype.find('mal:extends/mal:type', ns)
    parent_area = extension_node.get('area').lower()
    parent_name = extension_node.get('name')
    parent = f"{parent_area}xml:{parent_name}"
    fields = []
    for f in datatype.findall('mal:field', ns):
        f_name = f.get('name')
        f_nillable = f.get('canBeNull', "false")
        type_node = f.find('mal:type', ns)
        type_area = type_node.get('area').lower()
        type_name = type_node.get('name')
        type_list = type_node.get('list', "false")
        if type_list == "true":
            type_name += "List"
        f_type = f"{type_area}xml:{type_name}"
    
        field_dict = {
            'name': f_name,
            'type': f_type
        }
        if f_nillable == "true":
            field_dict['nillable'] = "true"
        fields.append(field_dict)

    # do the translation    
    # create the nodes
    complexType = ET.Element("xs:complexType", {'name': name})
    complexContent = ET.Element("xs:complexContent")
    extension = ET.Element("xs:extension", {'base': parent})
    sequence = ET.Element("xs:sequence")
    # insert them into each other
    complexType.append(complexContent)
    complexContent.append(extension)
    extension.append(sequence)
    for f in fields:
        element = ET.Element("xs:element", f)
        sequence.append(element)
    return complexType

if __name__ == '__main__':
    import argparse
    
    parser = argparse.ArgumentParser(
                    prog='mal2xsd',
                    description='Translates a MAL XML definition to XSD schema, compliants with the XML encoding v2')
    
    parser.add_argument('INPUT', help="MAL definition input file")
    parser.add_argument('-o', '--output', help="output filename")
    parser.add_argument('-d', '--dependencies', nargs='*', help="dependencies in the form 'namespace location'. For instance 'urn:ccsds:schema:mo:malxml:2:mal:3 mo-malxml-2-mal-3.xsd'")
    parser.add_argument('--pretty', action='store_true', help="if set, indent the output")

    args = parser.parse_args()
    
    with open(args.INPUT) as f:
        xsd = xml_to_xsd(f.read(), dependencies = args.dependencies)
    
    if args.pretty:
        ET.indent(xsd)
    
    if args.output:
        xsd.write(args.output)
    else:
        print(ET.tostring(xsd.getroot()).decode('utf8'))
        

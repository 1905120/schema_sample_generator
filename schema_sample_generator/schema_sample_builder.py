import random

import string
from datetime import datetime, timedelta
import json

import random
import string

def generate_context_value(key: str, value_type: str):
    key_lower = key.lower() if key else None
    if not key_lower:
        if value_type == "string":
            return "sample_string"
        else:
            return "sample_int"
    # ---------- STRING CONTEXTS ----------
    if value_type == "string":

        # Name contexts
        if any(w in key_lower for w in ["name", "customer", "account_holder"]):
            return random.choice(["John Doe", "Ayesha Banu", "Kumar Raja", "Sarah Thomas"])

        # IDs
        if "id" in key_lower:
            return "ID" + ''.join(random.choices(string.digits, k=6))

        # Account numbers
        if any(w in key_lower for w in ["accountnumber", "account_no", "acct"]):
            return ''.join(random.choices(string.digits, k=12))

        # IFSC / SWIFT Codes
        if "ifsc" in key_lower:
            return "HDFC0001234"
        if "swift" in key_lower:
            return "HDFCINBBXXX"

        # Email
        if "mail" in key_lower:
            return "sample.user@example.com"

        # Phone / mobile
        if any(w in key_lower for w in ["phone", "mobile", "contact"]):
            return "9876543210"

        # Address
        if "address" in key_lower:
            return "6-1-28A-15 New Colony, Singampunari"

        # Currency
        if "currency" in key_lower:
            return random.choice(["INR", "USD", "EUR", "GBP"])

        # Fee / charge descriptions
        if any(w in key_lower for w in ["fee", "charge", "commission"]):
            return random.choice(["Processing Fee", "Service Charge", "GST Fee"])

        # Date (string type)
        if any(w in key_lower for w in ["date"]):
            return "2025-01-15"

        # Status
        if "status" in key_lower:
            return random.choice(["ACTIVE", "INACTIVE", "PENDING"])

        # Generic description
        if any(w in key_lower for w in ["description", "desc", "info"]):
            return "Sample description related to " + key

        # DEFAULT fallback
        return "sample_string"

    # ---------- INTEGER CONTEXTS ----------
    if value_type in ["integer", "number"]:

        # money / amount
        if any(w in key_lower for w in ["amount", "fee", "balance", "value"]):
            return random.randint(100, 50000)

        # count / quantity
        if any(w in key_lower for w in ["count", "qty", "quantity", "size"]):
            return random.randint(1, 100)

        # age
        if "age" in key_lower:
            return random.randint(18, 70)

        # year
        if "year" in key_lower:
            return random.randint(1990, 2025)

        # code numbers
        if any(w in key_lower for w in ["code", "number", "no"]):
            return random.randint(1000, 999999)

        # DEFAULT fallback
        return 12345

    # ---------- BOOLEAN ----------
    if value_type == "boolean":
        return random.choice([True, False])

    # Unknown type fallback
    return None



def generate_sample(SCHEMA, key = None):

    out_json = {}

    schema_type = SCHEMA.get("type", None)

    if schema_type == "object":
        properties = SCHEMA.get("properties", {})
        for prop in properties:
            if prop ==  "paymentInstruction":
                bre = ""
            schema_type = properties[prop].get("type", "string")
            out_json[prop] = generate_sample(properties[prop], prop)

    elif schema_type == "array":
        
        if "minItems" in SCHEMA:
            minItems = SCHEMA["minItems"]
        else:
            minItems = None
        if "maxItems" in SCHEMA:
            maxItems =  SCHEMA["maxItems"]
        else:
            maxItems = None
        if "uniqueItems" in SCHEMA:
            uniqueItems = SCHEMA["uniqueItems"]
        else:
            uniqueItems = None
        if "contains" in SCHEMA:
            contains = SCHEMA["contains"]
        else:
            contains = None
        if "maxContains" in SCHEMA:
            maxContains = SCHEMA["maxContains"]
        else:
            maxContains = None
        if "minContains" in SCHEMA:
            minContains = SCHEMA["minContains"]
        else:
            minContains = None

        items = SCHEMA.get("items", [])
        prefixItems = SCHEMA.get("prefixItems", [])
        out_json = []
        if isinstance(items, bool) :
            for each_item in prefixItems:
                out_json.append(generate_sample(each_item))
        else:
            if "type" in items:
                array_schema_type = SCHEMA.get("type", None)
            else:
                if 'properties' in items:
                    array_schema_type = "object"
                    items["type"] = array_schema_type
                else:
                    array_schema_type = None

            # if contains:
            #     if "properties" in SCHEMA["contains"] and "properties" in items:
            #         for each_contain_prop in SCHEMA["contains"]["properties"]:
            #             if each_contain_prop not in items["properties"]:
            #                 items["properties"].update[each_contain_prop]
            #     else:
            #         if "const" in SCHEMA["contains"]:
            #             out_json.append(SCHEMA["contains"]["const"])
            #         elif "type" in SCHEMA["contains"] :
            #             if SCHEMA["contains"]["type"] not in items["type"]:
            #                 temp = []
            #                 if not isinstance(items["type"], list):
            #                     for each_t in [items["type"]]:
            #                         temp.append(each_t)
            #                 temp.append(SCHEMA["contains"]["type"])
            #                 items["type"] = temp
            #         elif {"type" : SCHEMA["contains"]["type"]} not in items :
            #             items["type"] = SCHEMA["contains"]["type"]    
            if array_schema_type:
                # if "type" in items:
                #     if isinstance(items["type"], list):
                #         available_types = items["type"]
                #         if not isinstance(available_types, list):
                #             available_types = [available_types]
                #         for each_type in available_types:
                #             items["type"] = each_type
                #             out_json.append(generate_sample(items))
                #     else:
                #         out_json.append(generate_sample(items))
                out_json.append(generate_sample(items))
            else:
                
                for each_item in items:
                    out_json.append(generate_sample({each_item : items[each_item]}))
                # out_json.append(generate_sample({each_item : items[each_item]}))
                if not items:
                    items = SCHEMA.get("properties", [])
                    if isinstance(items, list):
                        for val in items:
                            for key, value in val.items():
                                if "type" not in value:
                                    value = {"type" : value}
                                out_json.append({key : generate_sample(value)})
            
    elif schema_type in ["number", "integer", "string"]:
        return generate_context_value(key, schema_type)

    elif schema_type == "boolean":
        return random.choice([True, False])

    elif schema_type == "null":
        return None
        
    return out_json

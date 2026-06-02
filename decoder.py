from typing import Any, Dict


JsonValue=Any
TokenMap=Dict[str,str]


def decode_value(value:JsonValue,token_to_key:TokenMap)->JsonValue:
    """
    Recursively restore tokenized JSON back to its original key names.
    """
    if isinstance(value,dict):
        decoded_obj={}
        for token,val in value.items():
            original_key=token_to_key.get(token,token)
            decoded_obj[original_key]=decode_value(val,token_to_key)
        return decoded_obj

    if isinstance(value,list):
        return [decode_value(item,token_to_key) for item in value]

    return value


def decode_json(token_map:TokenMap,encoded_data:JsonValue)->JsonValue:
    """
    Decode tokenized JSON back to the original structure.
    """
    return decode_value(encoded_data,token_map)
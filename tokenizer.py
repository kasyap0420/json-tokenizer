import json
from typing import Any, Dict, List, Tuple


JsonValue=Any
TokenMap=Dict[str,str]


def parse_json_text(json_text:str)->Tuple[JsonValue,List[str]]:
    """
    Parse JSON text and return:
    1) the decoded Python object
    2) a de-duplicated list of duplicate keys found anywhere in the JSON tree

    The parser keeps the last value for duplicate keys, which matches Python's
    standard JSON object behavior, while still exposing the duplicates for
    diagnostics.
    """
    duplicate_keys:List[str]=[]

    def object_pairs_hook(pairs):
        obj={}
        seen=set()

        for key,value in pairs:
            if key in seen:
                duplicate_keys.append(key)
            seen.add(key)
            obj[key]=value

        return obj

    data=json.loads(json_text,object_pairs_hook=object_pairs_hook)
    seen_duplicate_keys=[]
    seen=set()

    for key in duplicate_keys:
        if key not in seen:
            seen.add(key)
            seen_duplicate_keys.append(key)

    return data,seen_duplicate_keys


def encode_value(value:JsonValue,key_to_token:TokenMap,token_to_key:TokenMap,counter:List[int])->JsonValue:
    """
    Recursively replace JSON object keys with stable short tokens.
    """
    if isinstance(value,dict):
        encoded_obj={}
        for key,val in value.items():
            if key not in key_to_token:
                token=f"T{counter[0]}"
                key_to_token[key]=token
                token_to_key[token]=key
                counter[0]+=1
            token=key_to_token[key]
            encoded_obj[token]=encode_value(val,key_to_token,token_to_key,counter)
        return encoded_obj

    if isinstance(value,list):
        return [encode_value(item,key_to_token,token_to_key,counter) for item in value]

    return value


def encode_json(data:JsonValue)->Tuple[TokenMap,JsonValue]:
    """
    Encode a parsed JSON object into tokenized form.

    Returns:
        token_to_key: { "T1": "name", ... }
        encoded_data: JSON structure with keys replaced by tokens
    """
    key_to_token:TokenMap={}
    token_to_key:TokenMap={}
    counter=[1]
    encoded_data=encode_value(data,key_to_token,token_to_key,counter)
    return token_to_key,encoded_data


def parse_and_encode(json_text:str)->Tuple[JsonValue,TokenMap,JsonValue,List[str]]:
    """
    Convenience helper for the app:
    parse JSON text -> encode -> return duplicate-key diagnostics too.
    """
    data,duplicate_keys=parse_json_text(json_text)
    token_map,encoded_data=encode_json(data)
    return data,token_map,encoded_data,duplicate_keys
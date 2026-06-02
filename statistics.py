import json
from typing import Any, Dict, List, Optional


JsonValue=Any


def count_json_depth(value:JsonValue,current_depth:int=0)->int:
    """
    Return the maximum nesting depth of a JSON value.
    Primitive values contribute one level.
    Empty objects/arrays also count as one level.
    """
    if isinstance(value,dict):
        if not value:
            return current_depth+1
        return max(count_json_depth(v,current_depth+1) for v in value.values())

    if isinstance(value,list):
        if not value:
            return current_depth+1
        return max(count_json_depth(item,current_depth+1) for item in value)

    return current_depth+1


def count_json_nodes(value:JsonValue)->int:
    """
    Count all nodes in the JSON tree including container nodes and leaf values.
    """
    if isinstance(value,dict):
        return 1+sum(count_json_nodes(v) for v in value.values())

    if isinstance(value,list):
        return 1+sum(count_json_nodes(item) for item in value)

    return 1


def count_json_collections(value:JsonValue)->int:
    """
    Count only collection nodes: dicts and lists.
    """
    if isinstance(value,dict):
        return 1+sum(count_json_collections(v) for v in value.values())

    if isinstance(value,list):
        return 1+sum(count_json_collections(item) for item in value)

    return 0


def count_key_occurrences(value:JsonValue)->int:
    """
    Count every object key occurrence in the JSON tree.
    """
    if isinstance(value,dict):
        total=0
        for val in value.values():
            total+=1
            total+=count_key_occurrences(val)
        return total

    if isinstance(value,list):
        return sum(count_key_occurrences(item) for item in value)

    return 0


def count_leaf_values(value:JsonValue)->int:
    """
    Count primitive leaf values in the JSON tree.
    """
    if isinstance(value,dict):
        return sum(count_leaf_values(val) for val in value.values())

    if isinstance(value,list):
        return sum(count_leaf_values(item) for item in value)

    return 1


def calculate_json_statistics(
    json_text:str,
    data:JsonValue,
    token_map:Dict[str,str],
    encoded_data:JsonValue,
    duplicate_keys:Optional[List[str]]=None
)->Dict[str,Any]:
    """
    Compute tokenization statistics for the UI.
    """
    original_size=len((json_text or "").encode("utf-8"))

    encoded_bundle={
        "token_map":token_map,
        "encoded_data":encoded_data
    }

    compact_encoded_text=json.dumps(
        encoded_bundle,
        ensure_ascii=False,
        separators=(",",":")
    )
    encoded_size=len(compact_encoded_text.encode("utf-8"))
    size_saved=original_size-encoded_size
    compression_ratio=(encoded_size/original_size*100) if original_size else 0.0

    duplicate_keys=duplicate_keys or []

    return {
        "original_size":original_size,
        "encoded_size":encoded_size,
        "size_saved":size_saved,
        "compression_ratio":compression_ratio,
        "unique_tokens":len(token_map),
        "total_key_occurrences":count_key_occurrences(data),
        "total_leaf_values":count_leaf_values(data),
        "json_depth":count_json_depth(data),
        "json_nodes":count_json_nodes(data),
        "json_collections":count_json_collections(data),
        "duplicate_keys_detected":len(duplicate_keys),
        "duplicate_keys":duplicate_keys
    }
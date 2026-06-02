import json
import time

import streamlit as st

import decoder
import statistics as project_statistics
import tokenizer
from utils import preview_text, read_uploaded_text, safe_json_dumps, utf8_size

MAX_PREVIEW_CHARS = 6000
LARGE_FILE_THRESHOLD = 2 * 1024 * 1024
SAFE_RENDER_BYTES = 150_000


st.set_page_config(
    page_title="JSON Tokenization Engine",
    page_icon="🔁",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
    <style>
        .block-container {
            max-width: 1180px;
            padding-top: 1rem;
            padding-bottom: 2rem;
        }

        h1, h2, h3, h4, p, li, span, label {
            word-break: break-word;
        }

        code, pre {
            white-space: pre-wrap !important;
            word-break: break-word !important;
        }

        div[data-testid="stButton"] > button,
        div[data-testid="stDownloadButton"] > button {
            width: 100%;
            border-radius: 10px;
        }

        div[data-testid="stFileUploader"] {
            width: 100%;
        }

        div[data-testid="stFileUploader"] section {
            padding: 0.45rem 0.25rem;
        }

        @media (max-width: 768px) {
            .block-container {
                padding-left: 0.75rem;
                padding-right: 0.75rem;
            }

            h1 {
                font-size: 1.7rem !important;
            }

            h2 {
                font-size: 1.35rem !important;
            }

            h3 {
                font-size: 1.1rem !important;
            }

            div[data-testid="stHorizontalBlock"] {
                gap: 0.5rem;
            }
        }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("JSON Tokenization Engine")
st.caption(
    "Upload a JSON file or paste JSON text. The app tokenizes keys recursively, "
    "shows a clean summary, verifies integrity, and restores the original JSON."
)

if "json_results" not in st.session_state:
    st.session_state.json_results = None

if "json_input_mode" not in st.session_state:
    st.session_state.json_input_mode = "Paste JSON"


@st.cache_data(show_spinner=False)
def process_json_text(json_text, source_name="PASTED_INPUT"):
    data, token_map, encoded_data, duplicate_keys = tokenizer.parse_and_encode(json_text)
    decoded_data = decoder.decode_json(token_map, encoded_data)
    stats = project_statistics.calculate_json_statistics(
        json_text,
        data,
        token_map,
        encoded_data,
        duplicate_keys=duplicate_keys,
    )

    return {
        "source_name": source_name,
        "data": data,
        "token_map": token_map,
        "encoded_data": encoded_data,
        "decoded_data": decoded_data,
        "stats": stats,
        "duplicate_keys": duplicate_keys,
    }


def render_json_block(title, data, file_name, key_suffix):
    json_text = safe_json_dumps(data, indent=4)

    with st.container(border=True):
        st.markdown(f"### {title}")

        if utf8_size(json_text) <= SAFE_RENDER_BYTES:
            st.json(data)
        else:
            st.info("Large output detected. Showing a preview only to keep the page responsive.")
            st.code(preview_text(json_text, MAX_PREVIEW_CHARS), language="json")

        st.download_button(
            label=f"Download {title}",
            data=json_text,
            file_name=file_name,
            mime="application/json",
            key=f"download_{key_suffix}",
            use_container_width=True,
        )


def render_summary(results):
    stats = results["stats"]
    decoded_match = results["decoded_data"] == results["data"]
    source_label = "Pasted JSON" if results["source_name"] == "PASTED_INPUT" else results["source_name"]

    if stats["size_saved"] > 0:
        space_message = f"Tokenized output is smaller by {stats['size_saved']} bytes."
        space_state = "success"
    elif stats["size_saved"] < 0:
        space_message = f"Tokenized output is larger by {abs(stats['size_saved'])} bytes."
        space_state = "warning"
    else:
        space_message = "Tokenized output is exactly the same size."
        space_state = "info"

    with st.container(border=True):
        st.subheader("Result Overview")

        c1, c2 = st.columns(2)
        c1.metric("Input Source", source_label)
        c2.metric("Integrity", "Verified ✓" if decoded_match else "Failed ✗")

        c3, c4 = st.columns(2)
        c3.metric("Processing Time", f"{results.get('processing_time', 0.0):.6f} s")
        c4.metric("Structure Depth", str(stats["json_depth"]))

        c5, c6 = st.columns(2)
        c5.metric("Original Size", f"{stats['original_size']} bytes")
        c6.metric("Tokenized Size", f"{stats['encoded_size']} bytes")

        c7, c8 = st.columns(2)
        c7.metric("Space Saved", f"{stats['size_saved']} bytes")
        c8.metric("Compression Ratio", f"{stats['compression_ratio']:.2f}%")

        if space_state == "success":
            st.success(space_message)
        elif space_state == "warning":
            st.warning(space_message)
        else:
            st.info(space_message)

        st.caption(
            "This summary is designed for normal users. Developer-only details remain hidden below."
        )


def render_verification(results):
    stats = results["stats"]
    decoded_match = results["decoded_data"] == results["data"]

    with st.container(border=True):
        st.subheader("Verification")
        if decoded_match:
            st.success("Decoded JSON matches the original JSON exactly.")
        else:
            st.error("Decoded JSON does not match the original JSON.")

        if stats["duplicate_keys_detected"]:
            st.warning(
                "Duplicate keys were found in the uploaded JSON object(s): "
                + ", ".join(stats["duplicate_keys"])
            )


def render_diagnostics(results):
    stats = results["stats"]
    decoded_match = results["decoded_data"] == results["data"]
    input_source = "Pasted JSON" if results["source_name"] == "PASTED_INPUT" else results["source_name"]

    with st.expander("Developer Diagnostics", expanded=False):
        st.text(f"Input Source: {input_source}")
        st.text(f"Integrity Check: {'Verified ✓' if decoded_match else 'Failed ✗'}")
        st.text(f"Unique Tokens Created: {stats['unique_tokens']}")
        st.text(f"JSON Keys Found: {stats['total_key_occurrences']}")
        st.text(f"Data Values Found: {stats['total_leaf_values']}")
        st.text(f"Structure Depth: {stats['json_depth']} Level(s)")
        st.text(f"Original JSON Size: {stats['original_size']} Bytes")
        st.text(f"Tokenized JSON Size: {stats['encoded_size']} Bytes")
        st.text(f"Space Saved: {stats['size_saved']} Bytes")
        st.text(f"Compression Result: {stats['compression_ratio']:.2f}%")

        if "processing_time" in results:
            st.text(f"Processing Time: {results['processing_time']:.6f} Seconds")


with st.container(border=True):
    st.subheader("Input")

    json_input_mode = st.radio(
        "Choose input mode",
        ["Paste JSON", "Upload JSON File"],
        horizontal=True,
        key="json_input_mode",
    )

    json_text = ""
    input_size = 0
    input_encoding = None
    source_name = "PASTED_INPUT"

    if json_input_mode == "Paste JSON":
        json_text = st.text_area(
          "Enter JSON",
        height=260,
       placeholder='{"director":{"name":"RGV","profession":"Film Director"},"films":["Shiva","Rangeela","Satya"],"year_started":1989,"active":true}',key="json_text_area",
)
    else:
        uploaded_json = st.file_uploader(
            "Upload JSON file",
            type=["json"],
            key="json_upload",
        )

        if uploaded_json is not None:
            source_name = uploaded_json.name
            json_text, input_size, input_encoding = read_uploaded_text(uploaded_json)

            if json_text is None:
                st.error("Uploaded file could not be decoded as text.")
                json_text = ""
            else:
                if input_size > LARGE_FILE_THRESHOLD:
                    st.warning(
                        "Large file detected. Heavy outputs will stay preview-only to keep the page responsive."
                    )
                st.caption(f"Uploaded file size: {input_size} bytes | Encoding: {input_encoding}")
                st.code(preview_text(json_text, MAX_PREVIEW_CHARS), language="json")

    run_clicked = st.button("Tokenize", key="json_tokenize_button", use_container_width=True)

if run_clicked:
    if not json_text.strip():
        st.warning("Please enter or upload valid JSON text.")
        st.session_state.json_results = None
    else:
        try:
            with st.spinner("Tokenizing JSON..."):
                start_time = time.perf_counter()
                st.session_state.json_results = process_json_text(json_text, source_name=source_name)
                st.session_state.json_results["processing_time"] = time.perf_counter() - start_time
        except json.JSONDecodeError:
            st.session_state.json_results = None
            st.error("Invalid JSON. Please enter valid JSON syntax.")
        except Exception as exc:
            st.session_state.json_results = None
            st.error(f"Unexpected error while processing JSON: {exc}")

if st.session_state.json_results:
    results = st.session_state.json_results
    stats = results["stats"]

    st.subheader("Statistics Panel")

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Original Size", f"{stats['original_size']} bytes")
    col2.metric("Tokenized Size", f"{stats['encoded_size']} bytes")
    col3.metric("Space Saved", f"{stats['size_saved']} bytes")
    col4.metric("Compression Ratio", f"{stats['compression_ratio']:.2f}%")

    col5, col6 = st.columns(2)
    col5.metric("Unique Tokens", str(stats["unique_tokens"]))
    col6.metric("JSON Keys Found", str(stats["total_key_occurrences"]))

    col7, col8 = st.columns(2)
    col7.metric("Data Values Found", str(stats["total_leaf_values"]))
    col8.metric("Structure Depth", str(stats["json_depth"]))

    st.caption(f"Processing time: {results.get('processing_time', 0.0):.6f} seconds")

    render_summary(results)
    render_verification(results)
    render_diagnostics(results)

    render_json_block("Token Map", results["token_map"], "token_map.json", "token_map")
    render_json_block("Encoded Data", results["encoded_data"], "encoded.json", "encoded_data")
    render_json_block("Decoded JSON", results["decoded_data"], "decoded.json", "decoded_data")
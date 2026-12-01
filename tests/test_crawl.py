"""Tests for the crawl module.

extract_page_data contract: returns a dict with the keys url, heading,
first_paragraph, outgoing_links, and image_urls. ``url`` is page_url
passed through unchanged. ``heading`` and ``first_paragraph`` follow the
get_heading_from_html / get_first_paragraph_from_html contracts; all five
keys are always present, with empty string / empty list values when
nothing is found. ``outgoing_links`` and ``image_urls`` are the <a> href
and <img> src values resolved to absolute URLs against page_url, in
document order, un-normalized.

get_first_paragraph_from_html contract: returns the text content of the
first <p> tag. When a <main> tag is present, only <p> tags inside it are
considered (and an empty result is returned if it contains none); without
<main>, the first <p> in the document wins.

get_urls_from_html contract: returns, in document order, every URL found
in an <a> tag's href attribute, rewritten to an absolute URL against
base_url (relative, root-relative, and protocol-relative hrefs included).
Results are not normalized, so they may differ from normalize_url's
canonical form; anchors without an href attribute are skipped.

get_heading_from_html contract: returns the text content of the first <h1>
tag, falling back to the first <h2> tag when no <h1> is present, or an
empty string when neither tag exists. A present-but-empty <h1> still wins
over the <h2> fallback.

normalize_url contract: two URLs normalize to the same string if and only if
they point to the same web page. In particular:

- The scheme is stripped (http and https are treated as equivalent).
- The host is lowercased; ``www`` is preserved.
- Default ports (80, 443) are removed; other ports are kept.
- The path is preserved verbatim, case included, with trailing slashes removed.
- Query parameters are sorted (by key, then value); an empty query is removed.
- The fragment is removed (it does not change which page is served).
- Percent-encoding hex digits are lowercased.
"""

import unittest

from crawl import (
    extract_page_data,
    get_first_paragraph_from_html,
    get_heading_from_html,
    get_urls_from_html,
    normalize_url,
)


class TestCrawl(unittest.TestCase):
    def test_normalize_url(self):
        input_url = "https://www.boot.dev/blog/path"
        actual = normalize_url(input_url)
        expected = "www.boot.dev/blog/path"
        self.assertEqual(actual, expected)

    def test_http_scheme_also_stripped(self):
        self.assertEqual(
            normalize_url("http://www.boot.dev/blog/path"),
            "www.boot.dev/blog/path",
        )

    def test_http_and_https_evaluate_equal(self):
        self.assertEqual(
            normalize_url("http://example.com/page"),
            normalize_url("https://example.com/page"),
        )

    def test_scheme_case_insensitive(self):
        self.assertEqual(
            normalize_url("HTTPS://EXAMPLE.COM/Blog"),
            "example.com/Blog",
        )

    def test_host_lowercased(self):
        self.assertEqual(
            normalize_url("https://Example.COM/blog"),
            "example.com/blog",
        )

    def test_path_case_preserved(self):
        self.assertEqual(
            normalize_url("https://example.com/Posts/Detail"),
            "example.com/Posts/Detail",
        )

    def test_www_preserved(self):
        self.assertEqual(normalize_url("https://www.boot.dev/"), "www.boot.dev")

    def test_already_normalized_url_unchanged(self):
        self.assertEqual(normalize_url("example.com/blog"), "example.com/blog")

    def test_default_https_port_removed(self):
        self.assertEqual(
            normalize_url("https://example.com:443/blog"),
            "example.com/blog",
        )

    def test_default_http_port_removed(self):
        self.assertEqual(
            normalize_url("http://example.com:80/blog"),
            "example.com/blog",
        )

    def test_non_default_port_kept(self):
        self.assertEqual(
            normalize_url("https://example.com:8080/blog"),
            "example.com:8080/blog",
        )

    def test_trailing_slash_removed(self):
        self.assertEqual(
            normalize_url("https://example.com/blog/"),
            "example.com/blog",
        )

    def test_multiple_trailing_slashes_removed(self):
        self.assertEqual(
            normalize_url("https://example.com/blog///"),
            "example.com/blog",
        )

    def test_inner_double_slash_preserved(self):
        self.assertEqual(
            normalize_url("https://example.com//weird//path"),
            "example.com//weird//path",
        )

    def test_root_path_and_root_slash(self):
        self.assertEqual(normalize_url("https://example.com"), "example.com")
        self.assertEqual(normalize_url("https://example.com/"), "example.com")

    def test_query_params_sorted(self):
        self.assertEqual(
            normalize_url("https://example.com/search?b=2&a=1"),
            "example.com/search?a=1&b=2",
        )

    def test_query_params_same_key_sorted_by_value(self):
        self.assertEqual(
            normalize_url("https://example.com/page?tag=b&tag=a"),
            "example.com/page?tag=a&tag=b",
        )

    def test_query_value_case_preserved(self):
        self.assertEqual(
            normalize_url("https://example.com/search?term=Hello%20World"),
            "example.com/search?term=Hello%20World",
        )

    def test_query_without_value_kept(self):
        self.assertEqual(
            normalize_url("https://example.com/page?flag"),
            "example.com/page?flag",
        )

    def test_empty_query_removed(self):
        self.assertEqual(
            normalize_url("https://example.com/page?"),
            "example.com/page",
        )

    def test_fragment_removed(self):
        self.assertEqual(
            normalize_url("https://example.com/page#section"),
            "example.com/page",
        )

    def test_fragment_after_query_removed(self):
        self.assertEqual(
            normalize_url("https://example.com/page?a=1#section"),
            "example.com/page?a=1",
        )

    def test_percent_encoding_hex_lowercased(self):
        self.assertEqual(
            normalize_url("https://example.com/a%2Fb"),
            "example.com/a%2fb",
        )

    def test_empty_string_returns_empty(self):
        self.assertEqual(normalize_url(""), "")

    def test_combined_edge_cases(self):
        self.assertEqual(
            normalize_url("HTTPS://Example.com:443/Blog/post/?b=2&a=1#frag"),
            "example.com/Blog/post?a=1&b=2",
        )


class TestGetHeadingFromHtml(unittest.TestCase):
    def test_returns_h1_text(self):
        self.assertEqual(
            get_heading_from_html("<html><h1>My Heading</h1></html>"),
            "My Heading",
        )

    def test_falls_back_to_h2_when_no_h1(self):
        self.assertEqual(
            get_heading_from_html("<html><h2>Sub Heading</h2></html>"),
            "Sub Heading",
        )

    def test_prefers_h1_over_h2(self):
        html = "<h2>Sub Heading</h2><h1>Main Heading</h1>"
        self.assertEqual(get_heading_from_html(html), "Main Heading")

    def test_returns_empty_when_no_heading(self):
        self.assertEqual(
            get_heading_from_html("<html><p>No heading here</p></html>"),
            "",
        )

    def test_returns_empty_for_empty_html(self):
        self.assertEqual(get_heading_from_html(""), "")

    def test_ignores_other_heading_levels(self):
        self.assertEqual(
            get_heading_from_html("<h3>Level Three</h3><h4>Level Four</h4>"),
            "",
        )

    def test_strips_surrounding_whitespace(self):
        self.assertEqual(
            get_heading_from_html("<h1>\n    Spaced Out\n</h1>"),
            "Spaced Out",
        )

    def test_nested_tags_produce_combined_text(self):
        self.assertEqual(
            get_heading_from_html("<h1>Hello <span>World</span></h1>"),
            "Hello World",
        )

    def test_first_h1_wins(self):
        self.assertEqual(get_heading_from_html("<h1>First</h1><h1>Second</h1>"), "First")

    def test_tag_name_is_case_insensitive(self):
        self.assertEqual(get_heading_from_html("<H1>Upper</H1>"), "Upper")

    def test_heading_with_attributes(self):
        self.assertEqual(
            get_heading_from_html('<h1 id="title" class="main">Titled</h1>'),
            "Titled",
        )

    def test_present_but_empty_h1_returns_empty_string(self):
        # A present-but-empty <h1> wins over the <h2> fallback.
        self.assertEqual(get_heading_from_html("<h1>   </h1><h2>Fallback</h2>"), "")


class TestGetFirstParagraphFromHtml(unittest.TestCase):
    def test_get_first_paragraph_from_html_basic(self):
        input_body = "<html><body><p>First body text.</p></body></html>"
        actual = get_first_paragraph_from_html(input_body)
        expected = "First body text."
        self.assertEqual(actual, expected)

    def test_get_first_paragraph_from_html_main_priority(self):
        input_body = """<html><body>
        <p>Outside paragraph.</p>
        <main>
            <p>Main paragraph.</p>
        </main>
    </body></html>"""
        actual = get_first_paragraph_from_html(input_body)
        expected = "Main paragraph."
        self.assertEqual(actual, expected)

    def test_returns_empty_when_no_paragraph(self):
        self.assertEqual(
            get_first_paragraph_from_html("<html><body><h1>Only a title</h1></body></html>"),
            "",
        )

    def test_returns_empty_for_empty_html(self):
        self.assertEqual(get_first_paragraph_from_html(""), "")

    def test_first_paragraph_in_main_wins(self):
        html = "<main><p>Main first.</p><p>Main second.</p></main>"
        self.assertEqual(get_first_paragraph_from_html(html), "Main first.")

    def test_first_paragraph_when_no_main(self):
        html = "<p>First.</p><p>Second.</p>"
        self.assertEqual(get_first_paragraph_from_html(html), "First.")

    def test_strips_surrounding_whitespace(self):
        html = "<main>\n  <p>\n    Body text.\n  </p>\n</main>"
        self.assertEqual(get_first_paragraph_from_html(html), "Body text.")

    def test_nested_tags_produce_combined_text(self):
        html = "<main><p>Hello <span>World</span></p></main>"
        self.assertEqual(get_first_paragraph_from_html(html), "Hello World")

    def test_main_without_paragraph_returns_empty(self):
        # <main> is present, so paragraphs outside it are not considered.
        html = "<main><h1>Just a title</h1></main><p>Outside.</p>"
        self.assertEqual(get_first_paragraph_from_html(html), "")

    def test_only_main_is_special(self):
        # Other structural tags are not treated specially; the first <p>
        # in the document wins.
        html = "<article><p>In article.</p></article>"
        self.assertEqual(get_first_paragraph_from_html(html), "In article.")

    def test_tag_names_case_insensitive(self):
        self.assertEqual(get_first_paragraph_from_html("<MAIN><P>Upper.</P></MAIN>"), "Upper.")


class TestGetUrlsFromHtml(unittest.TestCase):
    def test_get_urls_from_html_absolute(self):
        input_url = "https://crawler-test.com"
        input_body = (
            '<html><body><a href="https://crawler-test.com"><span>Boot.dev</span></a></body></html>'
        )
        actual = get_urls_from_html(input_body, input_url)
        expected = ["https://crawler-test.com"]
        self.assertEqual(actual, expected)

    def test_root_relative_url_converted_to_absolute(self):
        html = '<a href="/blog">Blog</a>'
        self.assertEqual(
            get_urls_from_html(html, "https://crawler-test.com"),
            ["https://crawler-test.com/blog"],
        )

    def test_document_relative_url_converted_to_absolute(self):
        html = '<a href="about.html">About</a>'
        self.assertEqual(
            get_urls_from_html(html, "https://crawler-test.com"),
            ["https://crawler-test.com/about.html"],
        )

    def test_relative_url_joined_against_base_path(self):
        html = '<a href="install">Install</a>'
        self.assertEqual(
            get_urls_from_html(html, "https://crawler-test.com/docs/guide"),
            ["https://crawler-test.com/docs/install"],
        )

    def test_parent_directory_relative_url(self):
        # Trailing slash: the base's last segment is a directory, so "../"
        # moves up from inside it.
        html = '<a href="../other">Other</a>'
        self.assertEqual(
            get_urls_from_html(html, "https://crawler-test.com/docs/guide/"),
            ["https://crawler-test.com/docs/other"],
        )

    def test_all_anchors_found_in_document_order(self):
        html = (
            '<a href="/first">1</a><a href="https://other.com/page">2</a><a href="third.html">3</a>'
        )
        self.assertEqual(
            get_urls_from_html(html, "https://crawler-test.com"),
            [
                "https://crawler-test.com/first",
                "https://other.com/page",
                "https://crawler-test.com/third.html",
            ],
        )

    def test_anchors_in_nested_elements(self):
        html = '<div><ul><li><a href="/deep">Deep</a></li></ul></div>'
        self.assertEqual(
            get_urls_from_html(html, "https://crawler-test.com"),
            ["https://crawler-test.com/deep"],
        )

    def test_anchor_with_extra_attributes(self):
        html = '<a href="/titled" class="btn" target="_blank">Titled</a>'
        self.assertEqual(
            get_urls_from_html(html, "https://crawler-test.com"),
            ["https://crawler-test.com/titled"],
        )

    def test_anchor_without_href_is_skipped(self):
        html = '<a>No href</a><a href="/real">Real</a>'
        self.assertEqual(
            get_urls_from_html(html, "https://crawler-test.com"),
            ["https://crawler-test.com/real"],
        )

    def test_no_anchors_returns_empty_list(self):
        html = "<html><body><p>No links here</p></body></html>"
        self.assertEqual(get_urls_from_html(html, "https://crawler-test.com"), [])

    def test_empty_html_returns_empty_list(self):
        self.assertEqual(get_urls_from_html("", "https://crawler-test.com"), [])

    def test_query_and_fragment_preserved(self):
        html = '<a href="/search?q=x&y=z#top">Search</a>'
        self.assertEqual(
            get_urls_from_html(html, "https://crawler-test.com"),
            ["https://crawler-test.com/search?q=x&y=z#top"],
        )

    def test_protocol_relative_url_converted(self):
        html = '<a href="//cdn.example.com/lib.js">Lib</a>'
        self.assertEqual(
            get_urls_from_html(html, "https://crawler-test.com"),
            ["https://cdn.example.com/lib.js"],
        )

    def test_duplicate_urls_all_returned(self):
        html = '<a href="/same">A</a><a href="/same">B</a>'
        self.assertEqual(
            get_urls_from_html(html, "https://crawler-test.com"),
            ["https://crawler-test.com/same", "https://crawler-test.com/same"],
        )

    def test_urls_returned_unnormalized(self):
        # urljoin lowercases the scheme of absolute URLs (RFC 3986 treats
        # schemes as case-insensitive), but nothing else is normalized:
        # host case, query order, and fragment are all preserved.
        html = '<a href="HTTPS://CRAWLER-TEST.COM/Path?B=2&A=1#frag">Raw</a>'
        self.assertEqual(
            get_urls_from_html(html, "https://crawler-test.com"),
            ["https://CRAWLER-TEST.COM/Path?B=2&A=1#frag"],
        )

    def test_mailto_url_included(self):
        # The contract is "all URLs found"; scheme filtering is a later step.
        html = '<a href="mailto:team@example.com">Mail</a>'
        self.assertEqual(
            get_urls_from_html(html, "https://crawler-test.com"),
            ["mailto:team@example.com"],
        )


class TestExtractPageData(unittest.TestCase):
    def test_extract_page_data_basic(self):
        input_url = "https://crawler-test.com"
        input_body = """<html><body>
        <h1>Test Title</h1>
        <p>This is the first paragraph.</p>
        <a href="/link1">Link 1</a>
        <img src="/image1.jpg" alt="Image 1">
    </body></html>"""
        actual = extract_page_data(input_body, input_url)
        expected = {
            "url": "https://crawler-test.com",
            "heading": "Test Title",
            "first_paragraph": "This is the first paragraph.",
            "outgoing_links": ["https://crawler-test.com/link1"],
            "image_urls": ["https://crawler-test.com/image1.jpg"],
        }
        self.assertEqual(actual, expected)

    def test_all_keys_present_with_empty_values_for_empty_html(self):
        self.assertEqual(
            extract_page_data("", "https://crawler-test.com"),
            {
                "url": "https://crawler-test.com",
                "heading": "",
                "first_paragraph": "",
                "outgoing_links": [],
                "image_urls": [],
            },
        )

    def test_all_keys_present_when_page_has_no_crawlable_content(self):
        self.assertEqual(
            extract_page_data(
                "<html><body><div><ul><li>Content</li></ul></div></body></html>",
                "https://crawler-test.com",
            ),
            {
                "url": "https://crawler-test.com",
                "heading": "",
                "first_paragraph": "",
                "outgoing_links": [],
                "image_urls": [],
            },
        )

    def test_heading_falls_back_to_h2(self):
        # extract_page_data delegates to get_heading_from_html.
        html = "<h2>Section Heading</h2>"
        result = extract_page_data(html, "https://crawler-test.com")
        self.assertEqual(result["heading"], "Section Heading")

    def test_missing_paragraph_returns_empty_string(self):
        html = "<h1>Title Only</h1>"
        result = extract_page_data(html, "https://crawler-test.com")
        self.assertEqual(result["first_paragraph"], "")

    def test_page_url_passed_through_unchanged(self):
        # The url key is page_url as given, not normalized or rewritten.
        page_url = "HTTPS://CRAWLER-TEST.COM/Path?B=2&A=1#frag"
        result = extract_page_data("<h1>Raw</h1>", page_url)
        self.assertEqual(result["url"], "HTTPS://CRAWLER-TEST.COM/Path?B=2&A=1#frag")

    def test_image_urls_resolved_against_page_url(self):
        html = '<img src="images/pic.png"><img src="/absolute.jpg">'
        result = extract_page_data(html, "https://crawler-test.com/blog/post")
        self.assertEqual(
            result["image_urls"],
            [
                "https://crawler-test.com/blog/images/pic.png",
                "https://crawler-test.com/absolute.jpg",
            ],
        )

    def test_multiple_links_and_images_in_document_order(self):
        html = "<a href='/a'>A</a><img src='/x.jpg'><a href='/b'>B</a>"
        result = extract_page_data(html, "https://crawler-test.com")
        self.assertEqual(
            result["outgoing_links"], ["https://crawler-test.com/a", "https://crawler-test.com/b"]
        )
        self.assertEqual(result["image_urls"], ["https://crawler-test.com/x.jpg"])

    def test_anchor_without_href_and_image_without_src_skipped(self):
        html = '<a>No link</a><img alt="No src"><img src="ok.jpg">'
        result = extract_page_data(html, "https://crawler-test.com")
        self.assertEqual(result["outgoing_links"], [])
        self.assertEqual(result["image_urls"], ["https://crawler-test.com/ok.jpg"])

    def test_absolute_urls_kept_as_is(self):
        html = (
            '<a href="https://other.example/page">Other</a><img src="https://cdn.example/pic.png">'
        )
        result = extract_page_data(html, "https://crawler-test.com")
        self.assertEqual(result["outgoing_links"], ["https://other.example/page"])
        self.assertEqual(result["image_urls"], ["https://cdn.example/pic.png"])


if __name__ == "__main__":
    unittest.main()

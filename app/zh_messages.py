"""Localized application notices. Never process the content of a record."""
import re

MESSAGES = {
    "The index returned an unsupported redirect.": "索引返回了不支持的重定向。",
    "Unsupported literature index.": "不支持此文献索引。",
    "The document is too large. Try fewer records or a local PDF.": "文档过大。请减少记录数或使用本地 PDF。",
    "Rate limit reached. Please wait before searching again.": "已达到请求频率上限，请稍后再检索。",
    "No accessible record at this identifier.": "此标识符没有可访问的记录。",
    "Could not read the index. Check the connection or import a file.": "无法读取索引。请检查网络连接或导入文件。",
    "Search could not be interpreted. Check terms and field syntax.": "无法解析检索式。请检查关键词和字段语法。",
    "The DOI returned by Europe PMC did not match the requested citation.": "Europe PMC 返回的 DOI 与所请求的文献不符。",
    "Crossref returned no usable metadata. Retry the query.": "Crossref 未返回可用的元数据。请重新检索。",
    "The DOI returned by Crossref did not match the requested citation.": "Crossref 返回的 DOI 与所请求的文献不符。",
    "Enter search terms or a DOI, up to 1,000 characters.": "请输入检索词或 DOI，最多 1,000 个字符。",
    "Use four-digit years in chronological order.": "请按时间先后顺序输入四位数年份。",
    "Choose 1–100 records per index.": "每个索引请选择 1–100 条记录。",
    "Choose Europe PMC, Crossref or both.": "请选择 Europe PMC、Crossref 或两者。",
    "Open access filtering is available in Europe PMC.": "开放获取筛选适用于 Europe PMC。",
    "Use a valid Europe PMC continuation.": "请使用有效的 Europe PMC 续查标记。",
    "Unexpected response from this index.": "索引返回了非预期的响应。",
    "Unexpected response. Try this index again.": "响应异常，请重试此索引。",
    "No readable passages found. Use a text-based PDF or add evidence manually.": "未找到可读取的段落。请使用文本型 PDF 或手动添加证据。",
    " has no structured cells. Check the original image or attachment.": "无结构化单元格。请核对原图或附件。",
    " exceeds the column limit. Check the original table.": "超出列数上限。请核对原表。",
    " has ambiguous spans. Check the article. CSV unavailable for this grid.": "的跨行或跨列信息不明确。请核对原文，此表无法导出为 CSV。",
    " has no readable data rows. Check the original table.": "无可读取的数据行。请核对原表。",
    "Select a record with a valid PMCID.": "请选择包含有效 PMCID 的记录。",
    "Use a UTF-8 JATS article no larger than 12 MB.": "请使用不超过 12 MB 的 UTF-8 编码 JATS 文章。",
    "Choose a valid UTF-8 JATS XML article.": "请选择有效的 UTF-8 编码 JATS XML 文章。",
    " You can also attach a matching JATS XML file.": "也可附上匹配的 JATS XML 文件。",
    "This XML uses unsupported entity declarations.": "此 XML 使用了不支持的实体声明。",
    "This article has no readable open full text at Europe PMC.": "Europe PMC 没有可读取的开放全文。",
    "The file is not a readable JATS XML article.": "无法将此文件读取为 JATS XML 文章。",
    "The XML structure is too deeply nested.": "XML 嵌套层级过多。",
    "Europe PMC provides no open body here. Use an accessible local PDF.": "Europe PMC 未提供开放正文，请使用可读取的本地 PDF。",
    "The article identifier did not match the requested record.": "文章标识符与所请求的记录不符。",
    "The article DOI differs from this citation. Check the source record.": "文章 DOI 与此条文献不符，请核对来源记录。",
    "The file needs a matching PMCID or DOI in its article metadata.": "文章元数据中须包含匹配的 PMCID 或 DOI。",
    "Use one PDF no larger than 12 MB.": "请选择一个不超过 12 MB 的 PDF。",
    "Could not extract this PDF. Use a non-encrypted text PDF or paste notes manually.": "无法提取此 PDF。请使用未加密的文本型 PDF 或手动粘贴笔记。",
    "No titles found. Check the format or include a Title column in the table.": "未找到标题。请检查格式或在表中加入 Title 列。",
    "Duplicate column names. Give each bibliography field a distinct heading.": "列名重复。请为各文献字段设置不同列名。",
    "Use a nonempty text file of up to 8 million characters.": "请使用不超过 800 万字符的非空文本文件。",
    "Check the bibliography encoding. Use UTF-8 text without null or replacement characters.": "请检查文献文件编码。请使用无空字符和替换字符的 UTF-8 文本。",
    "Choose a RIS, BibTeX, CSV or TSV bibliography.": "请选择 RIS、BibTeX、CSV 或 TSV 文献文件。",
    "Could not read this bibliography. Check quoting and column lengths.": "无法读取此文献文件。请检查引号及列长度。",
    "Split the bibliography into files of at most 3,000 records.": "请拆分文献文件，每个文件最多 3,000 条记录。",
    "Unknown library operation.": "未知的文献库操作。",
    "Use a full ASCII endpoint URL without spaces, fragments or credentials.": "请输入完整的 ASCII 接口网址，不含空格、片段或凭据。",
    "Use a model ID without slashes for this URL template.": "此网址模板要求模型标识不包含斜杠。",
    "Place the model placeholder in the path.": "请将模型占位符放在路径中。",
    "Check endpoint and port.": "请检查接口地址和端口。",
    "Use the full endpoint path. Put keys in the key field. Only an api-version query is supported.": "请提供完整的接口路径，将密钥填入密钥栏。查询参数仅支持 api-version。",
    "Use HTTPS for remote providers. HTTP is supported on loopback only.": "远程服务须使用 HTTPS。HTTP 仅适用于本机回环地址。",
    "Use a short JSON request template.": "请缩短 JSON 请求模板。",
    "Enter a valid JSON object as the request template.": "请输入有效的 JSON 对象作为请求模板。",
    "The JSON values must include both {message} and {system}.": "JSON 的值中须同时包含 {message} 和 {system}。",
    "Review and authorize the displayed request first.": "请先核对并授权所显示的请求。",
    "Provide a model name and message.": "请提供模型名称和消息。",
    "Provide a model ID and a message of up to 40,000 characters.": "请提供模型标识，消息不超过 40,000 个字符。",
    "Choose a supported request format.": "请选择受支持的请求格式。",
    "Enter a valid API key for this request.": "请为本次请求输入有效的 API 密钥。",
    "Choose an authentication method or an X- header name.": "请选择认证方法，或填写以 X- 开头的请求头名称。",
    "Key-free connections are available on loopback only.": "仅本机回环地址支持无密钥连接。",
    "Enter a dotted response path such as items.0.text.": "请输入以点分隔的响应路径，例如 items.0.text。",
    "Remove the credential from all fields except the API key field.": "请移除 API 密钥栏之外所有字段中的凭据。",
    "Ragged report table.": "报告表格各行列数不一致。",
    "Choose at least one section and keep the report below 1.75 million characters.": "请至少选择一节，报告总长度须少于 175 万字符。",
    "Check the selected sections.": "请检查所选章节。",
    "Could not embed the interval graphic.": "无法嵌入区间图。",
    "Use a table with 1–8 columns.": "请使用包含 1–8 列的表格。",
    "The report is too large. Use CSV for long tables.": "报告过大。长表请使用 CSV 导出。",
    "Check your model and request settings.": "请检查模型和请求设置。",
    "Check the API key.": "请检查 API 密钥。",
    "Check model permissions.": "请检查模型访问权限。",
    "Check the provider balance.": "请检查服务商账户余额。",
    "Check the model name and endpoint.": "请检查模型名称和接口地址。",
    "Rate limit or quota reached.": "已达到请求频率或配额上限。",
    "The model connection was interrupted. Check the connection and try again.": "模型连接中断，请检查连接后重试。",
    "Model unavailable. Check the connection, running local server and model name.": "模型不可用。请检查网络、本地服务运行状态和模型名称。",
    "No usable response. Check the selected format, response path and model ID.": "未获得可用的响应。请检查所选格式、响应路径和模型标识。",
    "Unknown action.": "未知操作。",
    "Reopen the local workspace.": "请重新打开本地工作区。",
    "Choose a smaller file. The request limit is 48 MB.": "请选择较小的文件。单次请求上限为 48 MB。",
    "Invalid request.": "请求无效。",
    "Invalid values. Check the input.": "数值无效，请检查输入。",
    "This operation could not finish. Check the file format and required fields.": "操作未能完成。请检查文件格式和必填字段。"
}


def error(message):
    if message in MESSAGES:
        return MESSAGES[message]
    if message.startswith('Provider returned HTTP '):
        code, _, hint = message[23:].partition('. ')
        return '服务商返回 HTTP ' + code + '。' + MESSAGES.get(hint, hint)
    if message.startswith(('Europe PMC — ', 'Crossref — ')):
        return re.sub(r'(Europe PMC|Crossref) — (.*?)(?= (?:Europe PMC|Crossref) — |$)',
                      lambda m: m[1] + ' — ' + error(m[2]), message)
    match = re.match(r'The index returned HTTP (\d+)\.', message)
    if match:
        return '索引返回 HTTP ' + match[1] + '。请检查检索式后重试。' + ('也可附上匹配的 JATS XML 文件。' if message.endswith('XML file.') else '')
    match = re.match(r'Extra fields at line (\d+)\.', message)
    if match:
        return '第 ' + match[1] + ' 行有多余字段。请检查分隔符，并将含分隔符的字段用引号括起。'
    for suffix, localized in MESSAGES.items():
        if suffix.startswith(' ') and message.endswith(suffix):
            prefix = message[:-len(suffix)]
            return (error(prefix) if suffix.startswith(' You') else prefix) + localized
    import zh_results
    return zh_results.error(message)


def library(result):
    if isinstance(result, dict):
        for key in ('warnings', 'tableWarnings'):
            if key in result:
                result[key] = [error(item) for item in result[key]]
    return result

// The tool's Word documents, in its own colours. How a document is written is in design/docx.js, shared by all the tools.
import { word } from "./design/docx.js";

export const { writeDocx, toHtml } = word({ ink: "A3170F", soft: "6B5C5C", line: "DFD3D2", fill: "F9E6E4" });

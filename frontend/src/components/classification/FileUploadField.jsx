import { FileText, FileSpreadsheet, UploadCloud, X } from "lucide-react";

function formatFileSize(bytes) {
    if (bytes < 1024) {
        return String(bytes) + " B";
    }

    if (bytes < 1024 * 1024) {
        return (bytes / 1024).toFixed(1) + " KB";
    }

    return (bytes / (1024 * 1024)).toFixed(1) + " MB";
}

function FileUploadField({
    id,
    title,
    description,
    accept,
    file,
    onFileChange,
    fileType,
}) {
    const FileIcon = fileType === "signal" ? FileSpreadsheet : FileText;

    function handleInputChange(event) {
        const selectedFile = event.target.files?.[0] || null;
        onFileChange(selectedFile);
    }

    function handleDrop(event) {
        event.preventDefault();
        const droppedFile = event.dataTransfer.files?.[0] || null;

        if (droppedFile) {
            onFileChange(droppedFile);
        }
    }

    function handleDragOver(event) {
        event.preventDefault();
    }

    function removeFile() {
        onFileChange(null);
        const input = document.getElementById(id);

        if (input) {
            input.value = "";
        }
    }

    return (
        <div className="file-upload-field">
            <div className="file-upload-heading">
                <span className="file-upload-icon"><FileIcon size={19} /></span>
                <div>
                    <h3>{title}</h3>
                    <p>{description}</p>
                </div>
            </div>

            <label
                className={"file-drop-zone " + (file ? "has-file" : "")}
                htmlFor={id}
                onDrop={handleDrop}
                onDragOver={handleDragOver}
            >
                <input
                    id={id}
                    type="file"
                    accept={accept}
                    onChange={handleInputChange}
                />
                {file ? (
                    <>
                        <span className="file-drop-icon file-drop-icon-success">
                            <FileIcon size={25} />
                        </span>
                        <strong className="selected-file-name">{file.name}</strong>
                        <span className="selected-file-size">{formatFileSize(file.size)}</span>
                        <span className="file-browse-label">Choose a different file</span>
                    </>
                ) : (
                    <>
                        <span className="file-drop-icon"><UploadCloud size={25} /></span>
                        <strong>Drop your file here</strong>
                        <span className="file-drop-or">or</span>
                        <span className="file-browse-label">Browse files</span>
                        <span className="file-format-note">Accepted format: {fileType === "signal" ? "CSV" : "TXT"}</span>
                    </>
                )}
            </label>

            {file && (
                <button className="file-remove-button" type="button" onClick={removeFile}>
                    <X size={14} /> Remove file
                </button>
            )}
        </div>
    );
}

export default FileUploadField;

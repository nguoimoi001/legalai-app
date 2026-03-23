class LegalDocumentModel {
  final String id;
  final String filename;
  final int fileSize;
  final String uploadDate;
  final String status;

  LegalDocumentModel({
    required this.id,
    required this.filename,
    required this.fileSize,
    required this.uploadDate,
    required this.status,
  });

  factory LegalDocumentModel.fromJson(Map<String, dynamic> json) {
    return LegalDocumentModel(
      id: json['id'] ?? '',
      filename: json['filename'] ?? '',
      fileSize: json['file_size'] ?? 0,
      uploadDate: json['upload_date'] ?? '',
      status: json['status'] ?? 'pending',
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'filename': filename,
      'file_size': fileSize,
      'upload_date': uploadDate,
      'status': status,
    };
  }

  String get fileSizeFormatted {
    if (fileSize < 1024) return '$fileSize B';
    if (fileSize < 1024 * 1024) return '${(fileSize / 1024).toStringAsFixed(1)} KB';
    return '${(fileSize / (1024 * 1024)).toStringAsFixed(1)} MB';
  }
}

class LegalDocumentDetailModel {
  final String id;
  final String filename;
  final String filePath;
  final int fileSize;
  final int textLength;
  final String textPreview;
  final String uploadDate;
  final String lastModified;
  final String status;

  LegalDocumentDetailModel({
    required this.id,
    required this.filename,
    required this.filePath,
    required this.fileSize,
    required this.textLength,
    required this.textPreview,
    required this.uploadDate,
    required this.lastModified,
    required this.status,
  });

  factory LegalDocumentDetailModel.fromJson(Map<String, dynamic> json) {
    return LegalDocumentDetailModel(
      id: json['id'] ?? '',
      filename: json['filename'] ?? '',
      filePath: json['file_path'] ?? '',
      fileSize: json['file_size'] ?? 0,
      textLength: json['text_length'] ?? 0,
      textPreview: json['text_preview'] ?? '',
      uploadDate: json['upload_date'] ?? '',
      lastModified: json['last_modified'] ?? '',
      status: json['status'] ?? 'pending',
    );
  }
}

class LegalDocsListResponse {
  final int total;
  final List<LegalDocumentModel> documents;
  final String vectorstoreStatus;
  final String? lastIndexed;

  LegalDocsListResponse({
    required this.total,
    required this.documents,
    required this.vectorstoreStatus,
    this.lastIndexed,
  });

  factory LegalDocsListResponse.fromJson(Map<String, dynamic> json) {
    return LegalDocsListResponse(
      total: json['total'] ?? 0,
      documents: (json['documents'] as List?)
              ?.map((e) => LegalDocumentModel.fromJson(e))
              .toList() ??
          [],
      vectorstoreStatus: json['vectorstore_status'] ?? 'unknown',
      lastIndexed: json['last_indexed'],
    );
  }
}

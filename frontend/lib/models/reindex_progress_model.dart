class ReindexProgressModel {
  final String taskId;
  final String status;
  final int progress;
  final int totalDocuments;
  final int processedDocuments;
  final String? currentDocument;
  final String? errorMessage;
  final String startedAt;
  final String? completedAt;

  ReindexProgressModel({
    required this.taskId,
    required this.status,
    required this.progress,
    required this.totalDocuments,
    required this.processedDocuments,
    this.currentDocument,
    this.errorMessage,
    required this.startedAt,
    this.completedAt,
  });

  factory ReindexProgressModel.fromJson(Map<String, dynamic> json) {
    return ReindexProgressModel(
      taskId: json['task_id'] ?? '',
      status: json['status'] ?? 'pending',
      progress: json['progress'] ?? 0,
      totalDocuments: json['total_documents'] ?? 0,
      processedDocuments: json['processed_documents'] ?? 0,
      currentDocument: json['current_document'],
      errorMessage: json['error_message'],
      startedAt: json['started_at'] ?? '',
      completedAt: json['completed_at'],
    );
  }

  bool get isCompleted => status == 'completed';
  bool get isFailed => status == 'failed';
  bool get isProcessing => status == 'processing';
  bool get isPending => status == 'pending';

  String get statusText {
    switch (status) {
      case 'completed':
        return 'Hoàn thành';
      case 'failed':
        return 'Thất bại';
      case 'processing':
        return 'Đang xử lý';
      case 'pending':
        return 'Chờ xử lý';
      default:
        return status;
    }
  }

  String get progressText {
    return '$processedDocuments/$totalDocuments tài liệu';
  }
}

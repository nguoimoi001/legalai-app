class AuditLogModel {
  final String id;
  final String userId;
  final String userEmail;
  final String action;
  final String? resourceType;
  final String? resourceId;
  final Map<String, dynamic>? details;
  final String? ipAddress;
  final String createdAt;

  AuditLogModel({
    required this.id,
    required this.userId,
    required this.userEmail,
    required this.action,
    this.resourceType,
    this.resourceId,
    this.details,
    this.ipAddress,
    required this.createdAt,
  });

  factory AuditLogModel.fromJson(Map<String, dynamic> json) {
    return AuditLogModel(
      id: json['id'] ?? '',
      userId: json['user_id'] ?? '',
      userEmail: json['user_email'] ?? '',
      action: json['action'] ?? '',
      resourceType: json['resource_type'],
      resourceId: json['resource_id'],
      details: json['details'] as Map<String, dynamic>?,
      ipAddress: json['ip_address'],
      createdAt: json['created_at'] ?? '',
    );
  }

  String get actionText {
    switch (action) {
      case 'upload_legal_document':
        return 'Upload văn bản';
      case 'delete_legal_document':
        return 'Xóa văn bản';
      case 'view_legal_documents':
        return 'Xem danh sách';
      case 'view_legal_document':
        return 'Xem chi tiết';
      case 'reindex_vectorstore':
        return 'Re-index VectorStore';
      case 'view_vectorstore_status':
        return 'Xem trạng thái VectorStore';
      case 'ensure_vectorstore':
        return 'Tạo VectorStore';
      case 'view_audit_logs':
        return 'Xem audit logs';
      default:
        return action;
    }
  }

  String get resourceTypeText {
    switch (resourceType) {
      case 'legal_document':
        return 'Văn bản pháp luật';
      case 'vectorstore':
        return 'VectorStore';
      case 'audit_log':
        return 'Audit Log';
      default:
        return resourceType ?? 'N/A';
    }
  }
}

class AuditLogsResponse {
  final int total;
  final int skip;
  final int limit;
  final List<AuditLogModel> logs;

  AuditLogsResponse({
    required this.total,
    required this.skip,
    required this.limit,
    required this.logs,
  });

  factory AuditLogsResponse.fromJson(Map<String, dynamic> json) {
    return AuditLogsResponse(
      total: json['total'] ?? 0,
      skip: json['skip'] ?? 0,
      limit: json['limit'] ?? 50,
      logs: (json['logs'] as List?)
              ?.map((e) => AuditLogModel.fromJson(e))
              .toList() ??
          [],
    );
  }
}

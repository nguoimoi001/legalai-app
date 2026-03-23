class VectorStoreStatusModel {
  final bool exists;
  final String path;
  final bool faissReady;
  final bool bm25Ready;
  final VectorStoreMetadata? metadata;
  final String health;
  final String? metadataError;

  VectorStoreStatusModel({
    required this.exists,
    required this.path,
    required this.faissReady,
    required this.bm25Ready,
    this.metadata,
    required this.health,
    this.metadataError,
  });

  factory VectorStoreStatusModel.fromJson(Map<String, dynamic> json) {
    return VectorStoreStatusModel(
      exists: json['exists'] ?? false,
      path: json['path'] ?? '',
      faissReady: json['faiss_ready'] ?? false,
      bm25Ready: json['bm25_ready'] ?? false,
      metadata: json['metadata'] != null
          ? VectorStoreMetadata.fromJson(json['metadata'])
          : null,
      health: json['health'] ?? 'unknown',
      metadataError: json['metadata_error'],
    );
  }

  bool get isHealthy => health == 'healthy';
  bool get isPartial => health == 'partial';
  bool get hasError => health == 'error';
  bool get notCreated => health == 'not_created';
}

class VectorStoreMetadata {
  final String created;
  final int totalChunks;
  final int totalDocuments;
  final String embeddingModel;
  final Map<String, int> sources;

  VectorStoreMetadata({
    required this.created,
    required this.totalChunks,
    required this.totalDocuments,
    required this.embeddingModel,
    required this.sources,
  });

  factory VectorStoreMetadata.fromJson(Map<String, dynamic> json) {
    return VectorStoreMetadata(
      created: json['created'] ?? '',
      totalChunks: json['total_chunks'] ?? 0,
      totalDocuments: json['total_documents'] ?? 0,
      embeddingModel: json['embedding_model'] ?? '',
      sources: Map<String, int>.from(json['sources'] ?? {}),
    );
  }

  String get totalSizeFormatted {
    // Estimate: ~1.5KB per chunk
    final sizeKB = (totalChunks * 1.5).toInt();
    if (sizeKB < 1024) return '$sizeKB KB';
    return '${(sizeKB / 1024).toStringAsFixed(1)} MB';
  }
}

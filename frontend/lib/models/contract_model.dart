class ContractModel {
  final String id;
  final String fileName;
  final String uploadDate;
  final String status; // 'processing', 'completed', 'failed'
  final int totalClauses;
  final RiskSummary riskSummary;
  final List<ClauseModel> clauses;

  ContractModel({
    required this.id,
    required this.fileName,
    required this.uploadDate,
    required this.status,
    required this.totalClauses,
    required this.riskSummary,
    required this.clauses,
  });

  factory ContractModel.fromJson(Map<String, dynamic> json) {
    return ContractModel(
      id: json['id'] ?? '',
      fileName: json['fileName'] ?? '',
      uploadDate: json['uploadDate'] ?? '',
      status: json['status'] ?? 'processing',
      totalClauses: json['totalClauses'] ?? 0,
      riskSummary: RiskSummary.fromJson(json['riskSummary'] ?? {}),
      clauses: (json['clauses'] as List?)
              ?.map((e) => ClauseModel.fromJson(e))
              .toList() ??
          [],
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'fileName': fileName,
      'uploadDate': uploadDate,
      'status': status,
      'totalClauses': totalClauses,
      'riskSummary': riskSummary.toJson(),
      'clauses': clauses.map((e) => e.toJson()).toList(),
    };
  }
}

class RiskSummary {
  final int low;
  final int medium;
  final int high;

  RiskSummary({
    required this.low,
    required this.medium,
    required this.high,
  });

  int get total => low + medium + high;

  factory RiskSummary.fromJson(Map<String, dynamic> json) {
    return RiskSummary(
      low: json['low'] ?? 0,
      medium: json['medium'] ?? 0,
      high: json['high'] ?? 0,
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'low': low,
      'medium': medium,
      'high': high,
    };
  }
}

class ClauseModel {
  final String id;
  final String content;
  final String category; 
  final String riskLevel; 
  final String riskDescription;
  final List<LegalReference> legalReferences;

  ClauseModel({
    required this.id,
    required this.content,
    required this.category,
    required this.riskLevel,
    required this.riskDescription,
    required this.legalReferences,
  });

  factory ClauseModel.fromJson(Map<String, dynamic> json) {
    return ClauseModel(
      id: json['id'] ?? '',
      content: json['content'] ?? '',
      category: json['category'] ?? '',
      riskLevel: json['riskLevel'] ?? 'low',
      riskDescription: json['riskDescription'] ?? '',
      legalReferences: (json['legalReferences'] as List?)
              ?.map((e) => LegalReference.fromJson(e))
              .toList() ??
          [],
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'content': content,
      'category': category,
      'riskLevel': riskLevel,
      'riskDescription': riskDescription,
      'legalReferences': legalReferences.map((e) => e.toJson()).toList(),
    };
  }
}

class LegalReference {
  final String lawName;
  final String article;
  final String content;
  final String explanation;

  LegalReference({
    required this.lawName,
    required this.article,
    required this.content,
    required this.explanation,
  });

  factory LegalReference.fromJson(Map<String, dynamic> json) {
    return LegalReference(
      lawName: json['lawName'] ?? '',
      article: json['article'] ?? '',
      content: json['content'] ?? '',
      explanation: json['explanation'] ?? '',
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'lawName': lawName,
      'article': article,
      'content': content,
      'explanation': explanation,
    };
  }
}

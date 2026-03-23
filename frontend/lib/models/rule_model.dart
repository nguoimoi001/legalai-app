class Rule {
  final String ruleId;
  final String ruleName;
  final String ruleType;
  final String category;
  final String severity;
  final String issueCategory;
  final String conditionType;
  final Map<String, dynamic> conditionConfig;
  final String messageTemplate;
  final String? legalReference;
  final String? recommendationTemplate;
  final bool isActive;
  final bool isSystemRule;
  final String? createdBy;
  final DateTime? createdAt;
  final String? updatedBy;
  final DateTime? updatedAt;
  final int executionOrder;
  final String? description;

  Rule({
    required this.ruleId,
    required this.ruleName,
    required this.ruleType,
    required this.category,
    required this.severity,
    required this.issueCategory,
    required this.conditionType,
    required this.conditionConfig,
    required this.messageTemplate,
    this.legalReference,
    this.recommendationTemplate,
    required this.isActive,
    required this.isSystemRule,
    this.createdBy,
    this.createdAt,
    this.updatedBy,
    this.updatedAt,
    required this.executionOrder,
    this.description,
  });

  factory Rule.fromJson(Map<String, dynamic> json) {
    return Rule(
      ruleId: json['rule_id'] ?? '',
      ruleName: json['rule_name'] ?? '',
      ruleType: json['rule_type'] ?? '',
      category: json['category'] ?? '',
      severity: json['severity'] ?? '',
      issueCategory: json['issue_category'] ?? '',
      conditionType: json['condition_type'] ?? '',
      conditionConfig: json['condition_config'] ?? {},
      messageTemplate: json['message_template'] ?? '',
      legalReference: json['legal_reference'],
      recommendationTemplate: json['recommendation_template'],
      isActive: json['is_active'] ?? true,
      isSystemRule: json['is_system_rule'] ?? false,
      createdBy: json['created_by'],
      createdAt: json['created_at'] != null 
          ? DateTime.parse(json['created_at']) 
          : null,
      updatedBy: json['updated_by'],
      updatedAt: json['updated_at'] != null 
          ? DateTime.parse(json['updated_at']) 
          : null,
      executionOrder: json['execution_order'] ?? 100,
      description: json['description'],
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'rule_id': ruleId,
      'rule_name': ruleName,
      'rule_type': ruleType,
      'category': category,
      'severity': severity,
      'issue_category': issueCategory,
      'condition_type': conditionType,
      'condition_config': conditionConfig,
      'message_template': messageTemplate,
      'legal_reference': legalReference,
      'recommendation_template': recommendationTemplate,
      'is_active': isActive,
      'is_system_rule': isSystemRule,
      'execution_order': executionOrder,
      'description': description,
    };
  }

  Rule copyWith({
    String? ruleId,
    String? ruleName,
    String? ruleType,
    String? category,
    String? severity,
    String? issueCategory,
    String? conditionType,
    Map<String, dynamic>? conditionConfig,
    String? messageTemplate,
    String? legalReference,
    String? recommendationTemplate,
    bool? isActive,
    bool? isSystemRule,
    int? executionOrder,
    String? description,
  }) {
    return Rule(
      ruleId: ruleId ?? this.ruleId,
      ruleName: ruleName ?? this.ruleName,
      ruleType: ruleType ?? this.ruleType,
      category: category ?? this.category,
      severity: severity ?? this.severity,
      issueCategory: issueCategory ?? this.issueCategory,
      conditionType: conditionType ?? this.conditionType,
      conditionConfig: conditionConfig ?? this.conditionConfig,
      messageTemplate: messageTemplate ?? this.messageTemplate,
      legalReference: legalReference ?? this.legalReference,
      recommendationTemplate: recommendationTemplate ?? this.recommendationTemplate,
      isActive: isActive ?? this.isActive,
      isSystemRule: isSystemRule ?? this.isSystemRule,
      createdBy: createdBy,
      createdAt: createdAt,
      updatedBy: updatedBy,
      updatedAt: updatedAt,
      executionOrder: executionOrder ?? this.executionOrder,
      description: description ?? this.description,
    );
  }

  String get severityLabel {
    switch (severity) {
      case 'critical':
        return 'Nghiêm trọng';
      case 'high':
        return 'Cao';
      case 'medium':
        return 'Trung bình';
      case 'low':
        return 'Thấp';
      case 'info':
        return 'Thông tin';
      default:
        return severity;
    }
  }

  String get categoryLabel {
    switch (category) {
      case 'working_hours':
        return 'Giờ làm việc';
      case 'salary':
        return 'Lương';
      case 'mandatory':
        return 'Bắt buộc';
      case 'fairness':
        return 'Công bằng';
      case 'test':
        return 'Test';
      default:
        return category;
    }
  }
}

class RuleParameter {
  final int paramId;
  final String paramName;
  final String paramType;
  final dynamic paramValue;
  final String? description;
  final String? updatedBy;
  final DateTime? updatedAt;
  final Map<String, dynamic>? validationRules;

  RuleParameter({
    required this.paramId,
    required this.paramName,
    required this.paramType,
    required this.paramValue,
    this.description,
    this.updatedBy,
    this.updatedAt,
    this.validationRules,
  });

  factory RuleParameter.fromJson(Map<String, dynamic> json) {
    return RuleParameter(
      paramId: json['param_id'] ?? 0,
      paramName: json['param_name'] ?? '',
      paramType: json['param_type'] ?? '',
      paramValue: json['param_value'],
      description: json['description'],
      updatedBy: json['updated_by'],
      updatedAt: json['updated_at'] != null 
          ? DateTime.parse(json['updated_at']) 
          : null,
      validationRules: json['validation_rules'],
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'param_name': paramName,
      'param_type': paramType,
      'param_value': paramValue,
      'description': description,
      'validation_rules': validationRules,
    };
  }
}

class RuleTestResult {
  final String ruleId;
  final String ruleName;
  final bool passed;
  final String severity;
  final String category;
  final String message;
  final String? legalReference;
  final String? recommendation;
  final Map<String, dynamic>? data;

  RuleTestResult({
    required this.ruleId,
    required this.ruleName,
    required this.passed,
    required this.severity,
    required this.category,
    required this.message,
    this.legalReference,
    this.recommendation,
    this.data,
  });

  factory RuleTestResult.fromJson(Map<String, dynamic> json) {
    return RuleTestResult(
      ruleId: json['rule_id'] ?? '',
      ruleName: json['rule_name'] ?? '',
      passed: json['passed'] ?? true,
      severity: json['severity'] ?? '',
      category: json['category'] ?? '',
      message: json['message'] ?? '',
      legalReference: json['legal_reference'],
      recommendation: json['recommendation'],
      data: json['data'],
    );
  }
}

class RuleStatistics {
  final int totalRules;
  final int activeRules;
  final Map<String, int> bySeverity;
  final Map<String, int> byCategory;
  final Map<String, int> byType;

  RuleStatistics({
    required this.totalRules,
    required this.activeRules,
    required this.bySeverity,
    required this.byCategory,
    required this.byType,
  });

  factory RuleStatistics.fromJson(Map<String, dynamic> json) {
    return RuleStatistics(
      totalRules: json['total_rules'] ?? 0,
      activeRules: json['active_rules'] ?? 0,
      bySeverity: Map<String, int>.from(json['by_severity'] ?? {}),
      byCategory: Map<String, int>.from(json['by_category'] ?? {}),
      byType: Map<String, int>.from(json['by_type'] ?? {}),
    );
  }
}

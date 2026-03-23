// Admin Dashboard Statistics Model

class AdminDashboardStats {
  final int totalContracts;
  final int contractsToday;
  final int contractsThisWeek;
  final int contractsThisMonth;
  final RiskDistribution riskDistribution;
  final List<TopRiskClause> topRiskClauses;
  final double avgProcessingTime;
  final List<ContractByDay> contractsByDay;

  AdminDashboardStats({
    required this.totalContracts,
    required this.contractsToday,
    required this.contractsThisWeek,
    required this.contractsThisMonth,
    required this.riskDistribution,
    required this.topRiskClauses,
    required this.avgProcessingTime,
    required this.contractsByDay,
  });

  factory AdminDashboardStats.fromJson(Map<String, dynamic> json) {
    return AdminDashboardStats(
      totalContracts: json['total_contracts'] ?? 0,
      contractsToday: json['contracts_today'] ?? 0,
      contractsThisWeek: json['contracts_this_week'] ?? 0,
      contractsThisMonth: json['contracts_this_month'] ?? 0,
      riskDistribution: RiskDistribution.fromJson(
        json['risk_distribution'] ?? {},
      ),
      topRiskClauses: (json['top_risk_clauses'] as List<dynamic>?)
              ?.map((e) => TopRiskClause.fromJson(e as Map<String, dynamic>))
              .toList() ??
          [],
      avgProcessingTime: (json['avg_processing_time'] ?? 0).toDouble(),
      contractsByDay: (json['contracts_by_day'] as List<dynamic>?)
              ?.map((e) => ContractByDay.fromJson(e as Map<String, dynamic>))
              .toList() ??
          [],
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'total_contracts': totalContracts,
      'contracts_today': contractsToday,
      'contracts_this_week': contractsThisWeek,
      'contracts_this_month': contractsThisMonth,
      'risk_distribution': riskDistribution.toJson(),
      'top_risk_clauses': topRiskClauses.map((e) => e.toJson()).toList(),
      'avg_processing_time': avgProcessingTime,
      'contracts_by_day': contractsByDay.map((e) => e.toJson()).toList(),
    };
  }
}

class RiskDistribution {
  final int low;
  final int medium;
  final int high;

  RiskDistribution({
    required this.low,
    required this.medium,
    required this.high,
  });

  factory RiskDistribution.fromJson(Map<String, dynamic> json) {
    return RiskDistribution(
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

  int get total => low + medium + high;

  double get lowPercentage => total > 0 ? (low / total) * 100 : 0;
  double get mediumPercentage => total > 0 ? (medium / total) * 100 : 0;
  double get highPercentage => total > 0 ? (high / total) * 100 : 0;
}

class TopRiskClause {
  final String id;
  final String contractId;
  final String title;
  final String contentPreview;
  final double riskScore;
  final String? category;

  TopRiskClause({
    required this.id,
    required this.contractId,
    required this.title,
    required this.contentPreview,
    required this.riskScore,
    this.category,
  });

  factory TopRiskClause.fromJson(Map<String, dynamic> json) {
    return TopRiskClause(
      id: json['id'] ?? '',
      contractId: json['contract_id'] ?? '',
      title: json['title'] ?? '',
      contentPreview: json['content_preview'] ?? '',
      riskScore: (json['risk_score'] ?? 0).toDouble(),
      category: json['category'],
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'contract_id': contractId,
      'title': title,
      'content_preview': contentPreview,
      'risk_score': riskScore,
      'category': category,
    };
  }
}

class ContractByDay {
  final String date;
  final int count;

  ContractByDay({
    required this.date,
    required this.count,
  });

  factory ContractByDay.fromJson(Map<String, dynamic> json) {
    return ContractByDay(
      date: json['date'] ?? '',
      count: json['count'] ?? 0,
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'date': date,
      'count': count,
    };
  }

  DateTime get dateTime => DateTime.parse(date);
}

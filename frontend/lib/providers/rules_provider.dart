import 'package:flutter/foundation.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../models/rule_model.dart';
import '../services/api_service.dart';

// Provider for RulesNotifier
final rulesProvider = ChangeNotifierProvider<RulesNotifier>((ref) {
  final apiService = ref.watch(apiServiceProvider);
  return RulesNotifier(apiService);
});

class RulesNotifier with ChangeNotifier {
  final ApiService _apiService;

  RulesNotifier(this._apiService);

  // State
  List<Rule> _rules = [];
  List<RuleParameter> _parameters = [];
  RuleStatistics? _statistics;
  bool _isLoading = false;
  String? _error;
  
  // Filters
  bool _activeOnly = false;
  String? _categoryFilter;
  String? _severityFilter;
  String? _ruleTypeFilter;
  String _searchQuery = '';

  // Getters
  List<Rule> get rules => _filteredRules;
  List<RuleParameter> get parameters => _parameters;
  RuleStatistics? get statistics => _statistics;
  bool get isLoading => _isLoading;
  String? get error => _error;
  bool get activeOnly => _activeOnly;
  String? get categoryFilter => _categoryFilter;
  String? get severityFilter => _severityFilter;
  String? get ruleTypeFilter => _ruleTypeFilter;
  String get searchQuery => _searchQuery;

  List<Rule> get _filteredRules {
    var filtered = _rules;
    
    // Search filter
    if (_searchQuery.isNotEmpty) {
      final query = _searchQuery.toLowerCase();
      filtered = filtered.where((rule) {
        return rule.ruleId.toLowerCase().contains(query) ||
               rule.ruleName.toLowerCase().contains(query) ||
               rule.description?.toLowerCase().contains(query) == true;
      }).toList();
    }
    
    return filtered;
  }

  // Set filters
  void setActiveOnly(bool value) {
    _activeOnly = value;
    notifyListeners();
    loadRules();
  }

  void setCategoryFilter(String? value) {
    _categoryFilter = value;
    notifyListeners();
    loadRules();
  }

  void setSeverityFilter(String? value) {
    _severityFilter = value;
    notifyListeners();
    loadRules();
  }

  void setRuleTypeFilter(String? value) {
    _ruleTypeFilter = value;
    notifyListeners();
    loadRules();
  }

  void setSearchQuery(String value) {
    _searchQuery = value;
    notifyListeners();
  }

  void clearFilters() {
    _activeOnly = false;
    _categoryFilter = null;
    _severityFilter = null;
    _ruleTypeFilter = null;
    _searchQuery = '';
    notifyListeners();
    loadRules();
  }

  // Load rules
  Future<void> loadRules() async {
    _isLoading = true;
    _error = null;
    notifyListeners();

    try {
      final response = await _apiService.getRules(
        activeOnly: _activeOnly,
        category: _categoryFilter,
        severity: _severityFilter,
        ruleType: _ruleTypeFilter,
      );

      _rules = (response['rules'] as List)
          .map((json) => Rule.fromJson(json))
          .toList();
      
      _error = null;
    } catch (e) {
      _error = e.toString();
      _rules = [];
    } finally {
      _isLoading = false;
      notifyListeners();
    }
  }

  // Load parameters
  Future<void> loadParameters() async {
    try {
      final response = await _apiService.getRuleParameters();
      _parameters = (response['parameters'] as List)
          .map((json) => RuleParameter.fromJson(json))
          .toList();
      notifyListeners();
    } catch (e) {
      _error = e.toString();
    }
  }

  // Load statistics
  Future<void> loadStatistics() async {
    try {
      final response = await _apiService.getRuleStatistics();
      _statistics = RuleStatistics.fromJson(response);
      notifyListeners();
    } catch (e) {
      _error = e.toString();
    }
  }

  // Create rule
  Future<bool> createRule(Rule rule) async {
    try {
      await _apiService.createRule(rule.toJson());
      await loadRules();
      await loadStatistics();
      return true;
    } catch (e) {
      _error = e.toString();
      notifyListeners();
      return false;
    }
  }

  // Update rule
  Future<bool> updateRule(String ruleId, Rule rule) async {
    try {
      await _apiService.updateRule(ruleId, rule.toJson());
      await loadRules();
      return true;
    } catch (e) {
      _error = e.toString();
      notifyListeners();
      return false;
    }
  }

  // Delete rule
  Future<bool> deleteRule(String ruleId) async {
    try {
      await _apiService.deleteRule(ruleId);
      await loadRules();
      await loadStatistics();
      return true;
    } catch (e) {
      _error = e.toString();
      notifyListeners();
      return false;
    }
  }

  // Toggle rule active status
  Future<bool> toggleRuleActive(String ruleId, bool isActive) async {
    try {
      await _apiService.toggleRuleActive(ruleId, isActive);
      await loadRules();
      await loadStatistics();
      return true;
    } catch (e) {
      _error = e.toString();
      notifyListeners();
      return false;
    }
  }

  // Test rule
  Future<List<RuleTestResult>?> testRule(
    String ruleId,
    String text,
    Map<String, dynamic>? context,
  ) async {
    try {
      final response = await _apiService.testRule(ruleId, text, context);
      final results = (response['results'] as List)
          .map((json) => RuleTestResult.fromJson(json))
          .toList();
      return results;
    } catch (e) {
      _error = e.toString();
      notifyListeners();
      return null;
    }
  }

  // Update parameter
  Future<bool> updateParameter(String paramName, RuleParameter parameter) async {
    try {
      await _apiService.updateRuleParameter(paramName, parameter.toJson());
      await loadParameters();
      return true;
    } catch (e) {
      _error = e.toString();
      notifyListeners();
      return false;
    }
  }

  // Get rule by ID
  Rule? getRuleById(String ruleId) {
    try {
      return _rules.firstWhere((rule) => rule.ruleId == ruleId);
    } catch (e) {
      return null;
    }
  }

  // Get parameter by name
  RuleParameter? getParameterByName(String paramName) {
    try {
      return _parameters.firstWhere((param) => param.paramName == paramName);
    } catch (e) {
      return null;
    }
  }

  // Bulk operations
  Future<bool> bulkActivateRules(List<String> ruleIds, bool isActive) async {
    try {
      await _apiService.bulkActivateRules(ruleIds, isActive);
      await loadRules();
      await loadStatistics();
      return true;
    } catch (e) {
      _error = e.toString();
      notifyListeners();
      return false;
    }
  }

  Future<bool> bulkDeleteRules(List<String> ruleIds) async {
    try {
      await _apiService.bulkDeleteRules(ruleIds);
      await loadRules();
      await loadStatistics();
      return true;
    } catch (e) {
      _error = e.toString();
      notifyListeners();
      return false;
    }
  }

  // Clear error
  void clearError() {
    _error = null;
    notifyListeners();
  }
}

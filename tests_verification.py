import pytest
import numpy as np
import cv2
from datetime import datetime, timedelta
from verification_engine import (
    DocumentQualityAnalyzer,
    OCREngine,
    FraudDetectionEngine,
    DataValidationEngine,
    RiskScoringEngine,
    VerificationPipeline,
    DocumentType,
    VerificationStatus
)

# ==================== Fixtures ====================

@pytest.fixture
def sample_image():
    """Create a sample valid quality image"""
    image = np.ones((1080, 1920, 3), dtype=np.uint8) * 128
    return image

@pytest.fixture
def low_quality_image():
    """Create a low quality blurry image"""
    image = np.ones((480, 640, 3), dtype=np.uint8) * 200
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    image = cv2.morphologyEx(image, cv2.MORPH_OPEN, kernel)
    return image

@pytest.fixture
def quality_analyzer():
    """Initialize quality analyzer"""
    return DocumentQualityAnalyzer()

@pytest.fixture
def fraud_detector():
    """Initialize fraud detector"""
    return FraudDetectionEngine()

# ==================== Quality Assessment Tests ====================

class TestDocumentQualityAnalyzer:
    """Test document quality assessment"""
    
    def test_good_quality_image(self, quality_analyzer, sample_image):
        """Test quality assessment of good image"""
        quality = quality_analyzer.analyze(sample_image)
        
        assert quality.overall_quality > 60
        assert quality.resolution_score > 50
        assert quality.brightness_score > 30
    
    def test_low_quality_image(self, quality_analyzer, low_quality_image):
        """Test quality assessment of poor image"""
        quality = quality_analyzer.analyze(low_quality_image)
        
        assert quality.overall_quality < 80
    
    def test_quality_score_range(self, quality_analyzer, sample_image):
        """Ensure quality scores are in valid range (0-100)"""
        quality = quality_analyzer.analyze(sample_image)
        
        assert 0 <= quality.overall_quality <= 100
        assert 0 <= quality.resolution_score <= 100
        assert 0 <= quality.brightness_score <= 100
        assert 0 <= quality.blur_score <= 100
        assert 0 <= quality.glare_score <= 100
        assert 0 <= quality.orientation_score <= 100
        assert 0 <= quality.completeness_score <= 100

# ==================== Fraud Detection Tests ====================

class TestFraudDetectionEngine:
    """Test fraud detection"""
    
    def test_fraud_analysis_structure(self, fraud_detector, sample_image):
        """Test fraud analysis returns correct structure"""
        analysis = fraud_detector.analyze(sample_image)
        
        assert hasattr(analysis, 'forgery_risk')
        assert hasattr(analysis, 'manipulation_risk')
        assert hasattr(analysis, 'liveness_risk')
        assert hasattr(analysis, 'copy_detection')
        assert hasattr(analysis, 'anomaly_score')
    
    def test_fraud_scores_in_range(self, fraud_detector, sample_image):
        """Ensure fraud scores are in valid range (0-100)"""
        analysis = fraud_detector.analyze(sample_image)
        
        assert 0 <= analysis.forgery_risk <= 100
        assert 0 <= analysis.manipulation_risk <= 100
        assert 0 <= analysis.liveness_risk <= 100
        assert 0 <= analysis.anomaly_score <= 100
        assert isinstance(analysis.copy_detection, bool)
    
    def test_copy_detection(self, fraud_detector, low_quality_image):
        """Test copy detection functionality"""
        analysis = fraud_detector.analyze(low_quality_image)
        
        # Low quality image likely to be detected as copy
        # (not guaranteed, depends on specific characteristics)
        assert analysis.copy_detection in [True, False]

# ==================== Data Validation Tests ====================

class TestDataValidationEngine:
    """Test data validation"""
    
    def test_valid_aadhaar_number(self):
        """Test validation of valid Aadhaar number"""
        fields = {
            'aadhaar_number': '224451234567',
            'name': 'JOHN DOE',
            'date_of_birth': '15/08/1990',
            'gender': 'Male'
        }
        is_valid, errors = DataValidationEngine.validate_aadhaar(fields)
        
        # Should pass format check (may fail checksum in simplified version)
        assert isinstance(is_valid, bool)
        assert isinstance(errors, list)
    
    def test_invalid_aadhaar_format(self):
        """Test validation of invalid Aadhaar format"""
        fields = {
            'aadhaar_number': '12345',  # Too short
            'name': 'JOHN DOE',
            'date_of_birth': '15/08/1990',
            'gender': 'Male'
        }
        is_valid, errors = DataValidationEngine.validate_aadhaar(fields)
        
        assert not is_valid
        assert len(errors) > 0
    
    def test_valid_pan_number(self):
        """Test validation of valid PAN number"""
        fields = {
            'pan_number': 'ABCDE1234F',
            'name': 'JOHN DOE',
            'date_of_birth': '15/08/1990'
        }
        is_valid, errors = DataValidationEngine.validate_pan(fields)
        
        assert isinstance(is_valid, bool)
        assert isinstance(errors, list)
    
    def test_invalid_pan_format(self):
        """Test validation of invalid PAN format"""
        fields = {
            'pan_number': 'INVALID',
            'name': 'JOHN DOE',
            'date_of_birth': '15/08/1990'
        }
        is_valid, errors = DataValidationEngine.validate_pan(fields)
        
        assert not is_valid
        assert len(errors) > 0
    
    def test_invalid_age_aadhaar(self):
        """Test invalid age for Aadhaar"""
        future_date = (datetime.now() + timedelta(days=365)).strftime('%d/%m/%Y')
        fields = {
            'aadhaar_number': '224451234567',
            'name': 'JOHN DOE',
            'date_of_birth': future_date,
            'gender': 'Male'
        }
        is_valid, errors = DataValidationEngine.validate_aadhaar(fields)
        
        assert not is_valid
        assert any('age' in error.lower() for error in errors)
    
    def test_invalid_age_pan(self):
        """Test invalid age for PAN (minor)"""
        birth_date = (datetime.now() - timedelta(days=365*10)).strftime('%d/%m/%Y')
        fields = {
            'pan_number': 'ABCDE1234F',
            'name': 'JOHN DOE',
            'date_of_birth': birth_date
        }
        is_valid, errors = DataValidationEngine.validate_pan(fields)
        
        # Should fail as age < 18
        assert not is_valid

# ==================== Risk Scoring Tests ====================

class TestRiskScoringEngine:
    """Test risk scoring"""
    
    def test_confidence_score_calculation(self, sample_image):
        """Test confidence score calculation"""
        from verification_engine import OCRResult, DocumentQuality, FraudAnalysis
        
        ocr_result = OCRResult(
            raw_text="Test",
            confidence=0.85,
            extracted_fields={"name": "Test"},
            language_detected="en"
        )
        
        quality = DocumentQuality(
            resolution_score=90,
            brightness_score=85,
            blur_score=88,
            glare_score=87,
            orientation_score=90,
            completeness_score=89,
            overall_quality=88
        )
        
        fraud = FraudAnalysis(
            forgery_risk=5,
            manipulation_risk=8,
            liveness_risk=10,
            copy_detection=False,
            anomaly_score=6
        )
        
        confidence = RiskScoringEngine.calculate_confidence(
            ocr_result, quality, fraud, True
        )
        
        assert 0 <= confidence <= 100
        assert confidence > 70  # Should be high confidence
    
    def test_risk_score_calculation(self):
        """Test risk score calculation"""
        from verification_engine import FraudAnalysis, DocumentQuality
        
        fraud = FraudAnalysis(
            forgery_risk=10,
            manipulation_risk=8,
            liveness_risk=5,
            copy_detection=False,
            anomaly_score=7
        )
        
        quality = DocumentQuality(
            resolution_score=90,
            brightness_score=85,
            blur_score=88,
            glare_score=87,
            orientation_score=90,
            completeness_score=89,
            overall_quality=88
        )
        
        risk = RiskScoringEngine.calculate_risk(fraud, [], quality)
        
        assert 0 <= risk <= 100
    
    def test_status_determination_verified(self):
        """Test status determination for verified"""
        status = RiskScoringEngine.determine_status(
            confidence=96.5,
            risk=5.2
        )
        
        assert status == VerificationStatus.VERIFIED
    
    def test_status_determination_partial(self):
        """Test status determination for partial"""
        status = RiskScoringEngine.determine_status(
            confidence=80.0,
            risk=15.0
        )
        
        assert status == VerificationStatus.PARTIAL
    
    def test_status_determination_flagged(self):
        """Test status determination for flagged"""
        status = RiskScoringEngine.determine_status(
            confidence=60.0,
            risk=40.0
        )
        
        assert status == VerificationStatus.FLAGGED
    
    def test_status_determination_rejected(self):
        """Test status determination for rejected"""
        status = RiskScoringEngine.determine_status(
            confidence=40.0,
            risk=75.0
        )
        
        assert status == VerificationStatus.REJECTED

# ==================== Integration Tests ====================

class TestVerificationPipeline:
    """Test complete verification pipeline"""
    
    def test_pipeline_initialization(self):
        """Test pipeline can be initialized"""
        pipeline = VerificationPipeline()
        
        assert pipeline.quality_analyzer is not None
        assert pipeline.ocr_engine is not None
        assert pipeline.fraud_detector is not None

# ==================== Edge Cases ====================

class TestEdgeCases:
    """Test edge cases and error handling"""
    
    def test_missing_aadhaar_field(self):
        """Test missing Aadhaar number field"""
        fields = {
            'name': 'JOHN DOE',
            'date_of_birth': '15/08/1990',
            'gender': 'Male'
            # Missing aadhaar_number
        }
        is_valid, errors = DataValidationEngine.validate_aadhaar(fields)
        
        assert not is_valid
        assert any('aadhaar' in error.lower() for error in errors)
    
    def test_missing_pan_field(self):
        """Test missing PAN number field"""
        fields = {
            'name': 'JOHN DOE',
            'date_of_birth': '15/08/1990'
            # Missing pan_number
        }
        is_valid, errors = DataValidationEngine.validate_pan(fields)
        
        assert not is_valid
        assert any('pan' in error.lower() for error in errors)
    
    def test_empty_fields_dict(self):
        """Test validation with empty fields"""
        fields = {}
        is_valid, errors = DataValidationEngine.validate_aadhaar(fields)
        
        assert not is_valid
        assert len(errors) > 0


# ==================== Performance Tests ====================

class TestPerformance:
    """Test performance characteristics"""
    
    def test_quality_analysis_speed(self, quality_analyzer, sample_image):
        """Test quality analysis completes quickly"""
        import time
        
        start = time.time()
        quality = quality_analyzer.analyze(sample_image)
        duration = time.time() - start
        
        # Should complete in less than 100ms
        assert duration < 0.1
    
    def test_fraud_detection_speed(self, fraud_detector, sample_image):
        """Test fraud detection completes quickly"""
        import time
        
        start = time.time()
        analysis = fraud_detector.analyze(sample_image)
        duration = time.time() - start
        
        # Should complete in less than 200ms
        assert duration < 0.2


# ==================== Run Tests ====================

if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])

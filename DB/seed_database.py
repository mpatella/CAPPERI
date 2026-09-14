from DB.database_config import SessionLocal
from DB.context_repository import create_context
from DB.object_type_repository import create_object_type
from DB.algorithm_repository import create_algorithm
from DB import pipeline_repository
from Models.ObjectType import ObjectType
from Models.Algorithm import Algorithm
from Models.Pipeline import Pipeline


def build_and_save_pipeline(db, pipeline_name, context_id, start_type_name, steps):
    """Build a runtime Pipeline from typed steps and persist it in the database.

    Each step is a tuple:
        (algorithm_name, input_type, output_type, cost)

    The helper uses the runtime Pipeline model so exact input/output compatibility is
    checked while the example pipelines are created.
    """
    pipeline = Pipeline(ObjectType(start_type_name))

    for alg_name, input_type, output_type, cost in steps:
        algorithm = Algorithm(
            name=alg_name,
            input_type=ObjectType(input_type),
            output_type=ObjectType(output_type),
            cost=cost,
        )
        pipeline.add_step(algorithm)

    pipeline_repository.create_pipeline(
        db=db,
        pipeline=pipeline,
        name=pipeline_name,
        context_id=context_id,
    )


def seed_db():
    """Populate the example healthcare hierarchy used in the CAPPERI paper."""
    db = SessionLocal()

    try:
        # 1. Context hierarchy
        ctx_hospital = create_context(db, "Hospital")
        ctx_diagnostics = create_context(db, "Diagnostics", ctx_hospital.id)
        ctx_monitoring = create_context(db, "Monitoring", ctx_hospital.id)
        ctx_tac = create_context(db, "CTscan", ctx_diagnostics.id)
        ctx_rm = create_context(db, "MRI", ctx_diagnostics.id)
        ctx_activity = create_context(db, "Sport", ctx_monitoring.id)

        # 2. ObjectTypes: generic types are placed at the root and inherited.
        for name in ["RawData", "CleanData", "FeatureData", "Report"]:
            create_object_type(db, name, context_id=ctx_hospital.id)

        for name in ["MedicalImage", "ProcessedImage", "Diagnosis"]:
            create_object_type(db, name, context_id=ctx_diagnostics.id)

        for name in ["CTscan_Image", "CTscan_Processed", "CTscan_Diagnosis"]:
            create_object_type(db, name, context_id=ctx_tac.id)

        for name in ["RM_Image", "RM_Processed", "RM_Diagnosis"]:
            create_object_type(db, name, context_id=ctx_rm.id)

        for name in ["SensorData", "TimeSeries", "Alert"]:
            create_object_type(db, name, context_id=ctx_monitoring.id)

        for name in ["GPSData", "ActivityPattern", "PerformanceReport"]:
            create_object_type(db, name, context_id=ctx_activity.id)

        # 3. Algorithms
        algorithms = [
            ("clean_data", "RawData", "CleanData", 1.0, ctx_hospital.id),
            ("extract_features", "CleanData", "FeatureData", 1.0, ctx_hospital.id),
            ("generate_report", "FeatureData", "Report", 1.0, ctx_hospital.id),
            ("convert_to_image", "RawData", "MedicalImage", 1.0, ctx_diagnostics.id),
            ("enhance_image", "MedicalImage", "ProcessedImage", 1.0, ctx_diagnostics.id),
            ("diagnose", "ProcessedImage", "Diagnosis", 2.0, ctx_diagnostics.id),
            ("tac_reconstruction", "MedicalImage", "CTscan_Image", 2.0, ctx_tac.id),
            ("tac_filtering", "CTscan_Image", "CTscan_Processed", 1.0, ctx_tac.id),
            ("tac_analysis", "CTscan_Processed", "CTscan_Diagnosis", 2.0, ctx_tac.id),
            ("rm_reconstruction", "MedicalImage", "RM_Image", 2.0, ctx_rm.id),
            ("rm_denoising", "RM_Image", "RM_Processed", 1.0, ctx_rm.id),
            ("rm_analysis", "RM_Processed", "RM_Diagnosis", 2.0, ctx_rm.id),
            ("normalize_sensor", "RawData", "SensorData", 1.0, ctx_monitoring.id),
            ("build_timeseries", "SensorData", "TimeSeries", 1.0, ctx_monitoring.id),
            ("detect_anomaly", "TimeSeries", "Alert", 2.0, ctx_monitoring.id),
            ("gps_processing", "SensorData", "GPSData", 1.0, ctx_activity.id),
            ("pattern_detection", "GPSData", "ActivityPattern", 1.0, ctx_activity.id),
            ("performance_eval", "ActivityPattern", "PerformanceReport", 1.0, ctx_activity.id),
        ]
        for args in algorithms:
            create_algorithm(db, *args)

        # 4. Example pipelines demonstrate reuse through context inheritance.
        build_and_save_pipeline(
            db,
            "Generic_pipeline",
            ctx_hospital.id,
            "RawData",
            [
                ("clean_data", "RawData", "CleanData", 1.0),
                ("extract_features", "CleanData", "FeatureData", 1.0),
                ("generate_report", "FeatureData", "Report", 1.0),
            ],
        )

        build_and_save_pipeline(
            db,
            "pipeline_Diagnostics",
            ctx_diagnostics.id,
            "RawData",
            [
                ("convert_to_image", "RawData", "MedicalImage", 1.0),
                ("enhance_image", "MedicalImage", "ProcessedImage", 1.0),
                ("diagnose", "ProcessedImage", "Diagnosis", 2.0),
            ],
        )

        build_and_save_pipeline(
            db,
            "pipeline_monitoring",
            ctx_monitoring.id,
            "RawData",
            [
                ("normalize_sensor", "RawData", "SensorData", 1.0),
                ("build_timeseries", "SensorData", "TimeSeries", 1.0),
                ("detect_anomaly", "TimeSeries", "Alert", 2.0),
            ],
        )

        build_and_save_pipeline(
            db,
            "pipeline_CTscan",
            ctx_tac.id,
            "RawData",
            [
                ("convert_to_image", "RawData", "MedicalImage", 1.0),
                ("tac_reconstruction", "MedicalImage", "CTscan_Image", 2.0),
                ("tac_filtering", "CTscan_Image", "CTscan_Processed", 1.0),
                ("tac_analysis", "CTscan_Processed", "CTscan_Diagnosis", 2.0),
            ],
        )

        build_and_save_pipeline(
            db,
            "pipeline_MRI",
            ctx_rm.id,
            "RawData",
            [
                ("convert_to_image", "RawData", "MedicalImage", 1.0),
                ("rm_reconstruction", "MedicalImage", "RM_Image", 2.0),
                ("rm_denoising", "RM_Image", "RM_Processed", 1.0),
                ("rm_analysis", "RM_Processed", "RM_Diagnosis", 2.0),
            ],
        )

        build_and_save_pipeline(
            db,
            "pipeline_sport",
            ctx_activity.id,
            "RawData",
            [
                ("normalize_sensor", "RawData", "SensorData", 1.0),
                ("gps_processing", "SensorData", "GPSData", 1.0),
                ("pattern_detection", "GPSData", "ActivityPattern", 1.0),
                ("performance_eval", "ActivityPattern", "PerformanceReport", 1.0),
            ],
        )

        print("CAPPERI example database populated successfully.")

    except Exception as exc:
        print("ERROR while populating CAPPERI example database:", exc)
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed_db()

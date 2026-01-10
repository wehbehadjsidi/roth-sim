"""
Flask API Server for Roth IRA Conversion Simulation
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import os
import traceback

from config import (
    DEFAULT_MARGINAL_TAX_RATE,
    MARGINAL_TAX_RATES,
    EXPECTED_RETURN,
    VOLATILITY,
    NUM_SIMULATIONS,
    STRATEGIES,
)
from services import (
    run_simulation_service,
    run_analysis_service,
    run_multi_scenario_service,
    create_error_response,
    create_success_response,
)

app = Flask(__name__)

# CORS for all /api/* routes
CORS(app, resources={r"/api/*": {"origins": "*"}})

app.config["JSON_SORT_KEYS"] = False


# ============================================================================
# HEALTH CHECK
# ============================================================================

@app.route("/api/health", methods=["GET"])
def health_check():
    return jsonify(
        {
            "success": True,
            "status": "healthy",
            "message": "Roth IRA Conversion API is running",
        }
    )


# ============================================================================
# CONFIGURATION
# ============================================================================

@app.route("/api/config", methods=["GET"])
def get_config():
    config_data = {
        "default_parameters": {
            "marginal_tax_rate": DEFAULT_MARGINAL_TAX_RATE,
            "expected_return": EXPECTED_RETURN,
            "volatility": VOLATILITY,
            "num_simulations": NUM_SIMULATIONS,
        },
        "available_tax_rates": MARGINAL_TAX_RATES,
        "strategies": {
            key: {
                "name": value["name"],
                "description": value["description"],
                "code": value["code"],
            }
            for key, value in STRATEGIES.items()
        },
        "parameter_ranges": {
            "marginal_tax_rate": {"min": 0.0, "max": 1.0, "default": DEFAULT_MARGINAL_TAX_RATE},
            "expected_return": {"min": -0.5, "max": 0.5, "default": EXPECTED_RETURN},
            "volatility": {"min": 0.0, "max": 1.0, "default": VOLATILITY},
            "num_simulations": {"min": 100, "max": 1_000_000, "default": NUM_SIMULATIONS},
        },
    }

    return jsonify(create_success_response(config_data))


# ============================================================================
# SIMULATION ENDPOINTS
# ============================================================================

@app.route("/api/simulate", methods=["POST", "OPTIONS"])
def simulate():
    # ✅ Handle CORS preflight
    if request.method == "OPTIONS":
        return "", 204

    try:
        params = request.get_json(silent=True) or {}
        results = run_simulation_service(params)
        return jsonify(create_success_response(results))
    except ValueError as e:
        return jsonify(create_error_response(e)), 400
    except Exception as e:
        print(f"Error in /api/simulate: {str(e)}")
        print(traceback.format_exc())
        return jsonify(create_error_response(e)), 500


@app.route("/api/analyze", methods=["POST", "OPTIONS"])
def analyze():
    # ✅ Handle CORS preflight
    if request.method == "OPTIONS":
        return "", 204

    try:
        params = request.get_json(silent=True) or {}
        results = run_analysis_service(params)
        return jsonify(create_success_response(results))
    except ValueError as e:
        return jsonify(create_error_response(e)), 400
    except Exception as e:
        print(f"Error in /api/analyze: {str(e)}")
        print(traceback.format_exc())
        return jsonify(create_error_response(e)), 500


@app.route("/api/multi-scenario", methods=["POST", "OPTIONS"])
def multi_scenario():
    # ✅ Handle CORS preflight
    if request.method == "OPTIONS":
        return "", 204

    try:
        params = request.get_json(silent=True) or {}
        results = run_multi_scenario_service(params)
        return jsonify(create_success_response(results))
    except ValueError as e:
        return jsonify(create_error_response(e)), 400
    except Exception as e:
        print(f"Error in /api/multi-scenario: {str(e)}")
        print(traceback.format_exc())
        return jsonify(create_error_response(e)), 500


# ============================================================================
# ERROR HANDLERS
# ============================================================================

@app.errorhandler(404)
def not_found(_):
    return (
        jsonify(
            {
                "success": False,
                "error": {"type": "NotFound", "message": "Endpoint not found"},
            }
        ),
        404,
    )


@app.errorhandler(405)
def method_not_allowed(_):
    return (
        jsonify(
            {
                "success": False,
                "error": {"type": "MethodNotAllowed", "message": "Method not allowed for this endpoint"},
            }
        ),
        405,
    )


# Keep a simple 500 handler for unexpected framework-level issues
@app.errorhandler(500)
def internal_error(_):
    return (
        jsonify(
            {
                "success": False,
                "error": {"type": "InternalServerError", "message": "Internal server error"},
            }
        ),
        500,
    )


# ============================================================================
# MAIN EXECUTION
# ============================================================================

def main():
    debug_mode = os.getenv("FLASK_DEBUG", "0") == "1"

    print("\n" + "=" * 70)
    print("ROTH IRA CONVERSION API SERVER")
    print("=" * 70)
    print("\nAvailable endpoints:")
    print("  GET  /api/health           - Health check")
    print("  GET  /api/config           - Get configuration")
    print("  POST /api/simulate         - Run single simulation")
    print("  POST /api/analyze          - Run with full analysis")
    print("  POST /api/multi-scenario   - Run multi-scenario analysis")
    print("\nServer will start on http://localhost:5001")
    print("=" * 70 + "\n")

    app.run(
        host="0.0.0.0",
        port=5001,
        debug=debug_mode,
    )


if __name__ == "__main__":
    main()

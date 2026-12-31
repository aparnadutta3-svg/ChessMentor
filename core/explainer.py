import logging

import chess

from core.llm_explainer import (
    explanation_is_consistent,
    generate_explanation,
    get_llm_provider,
    is_llm_enabled,
)

LOGGER = logging.getLogger(__name__)


def explain_move(
    board,
    recommended_move,
    engine_best_move,
    *,
    context=None
):
    explanation, _ = explain_move_with_source(
        board,
        recommended_move,
        engine_best_move,
        context=context,
    )
    return explanation


def explain_move_with_source(
    board,
    recommended_move,
    engine_best_move,
    *,
    context=None,
    provider_explanation=None,
    provider_source=None,
    allow_llm=True,
):
    if context is not None and (
        provider_explanation is not None
        or (allow_llm and is_llm_enabled())
    ):
        explanation = (
            provider_explanation
            if provider_explanation is not None
            else generate_explanation(context)
        )
        if explanation:
            if explanation_is_consistent(explanation, context):
                source = provider_source or get_llm_provider()
                if recommended_move == engine_best_move:
                    return (
                        f"{explanation} ChessMentor's recommendation, "
                        f"{recommended_move}, is also Stockfish's best move."
                    ), source
                return (
                    f"{explanation} ChessMentor recommends "
                    f"{recommended_move}; Stockfish's strongest candidate "
                    f"is {engine_best_move}."
                ), source
            LOGGER.warning(
                "LLM explanation contradicted lesson data; "
                "using rule-based explanation"
            )

    explanation = _offline_move_explanation(
        board,
        recommended_move,
        engine_best_move,
        context or {},
    )
    return explanation, "offline"


def _offline_move_explanation(board, recommended_move, engine_best_move, context):
    move = board.parse_san(recommended_move)
    piece = board.piece_at(move.from_square)
    piece_name = chess.piece_name(piece.piece_type)
    pieces = []

    if board.is_castling(move):
        pieces.append(
            "Plan: castle to tuck your king away and bring the rook toward play."
        )
    elif piece.piece_type in (chess.KNIGHT, chess.BISHOP):
        if board.fullmove_number <= 15:
            pieces.append(
                f"Plan: develop your {piece_name} to {chess.square_name(move.to_square)}. "
                "An active minor piece helps control central squares and prepares for the middlegame."
            )
        else:
            pieces.append(
                f"Plan: improve your {piece_name}'s activity by moving it to "
                f"{chess.square_name(move.to_square)}."
            )
    elif piece.piece_type == chess.PAWN and chess.square_file(move.to_square) in (3, 4):
        pieces.append(
            "Plan: use this central pawn to contest key squares and give your pieces room to develop."
        )

    if move.promotion:
        pieces.append(
            f"Promotion: the pawn becomes a {chess.piece_name(move.promotion)}, "
            "which changes the material balance sharply."
        )

    if board.is_capture(move):
        captured = board.piece_at(move.to_square)
        if board.is_en_passant(move):
            captured = chess.Piece(chess.PAWN, not board.turn)
        if captured:
            captured_name = chess.piece_name(captured.piece_type)
            pieces.append(
                f"Capture: this takes their {captured_name}. Check the recapture "
                "and the material left after the exchange."
            )

    after = board.copy()
    after.push(move)
    if after.is_check():
        pieces.append(
            "Threat: this gives check, so your opponent must answer the king attack before continuing their plan."
        )
    else:
        enemy = not board.turn
        attacked_targets = [
            (square, after.piece_at(square))
            for square in after.attacks(move.to_square)
            if after.piece_at(square)
            and after.piece_at(square).color == enemy
            and after.piece_at(square).piece_type != chess.KING
        ]
        if attacked_targets:
            square, target = max(
                attacked_targets,
                key=lambda item: item[1].piece_type,
            )
            pieces.append(
                f"Threat: the moved {piece_name} attacks their "
                f"{chess.piece_name(target.piece_type)} on "
                f"{chess.square_name(square)}. Check whether it is defended "
                "before trying to win it."
            )

    if not pieces:
        reasons = context.get("teaching_reasons") or []
        if reasons:
            pieces.append("Plan: " + "; ".join(str(reason).lower() for reason in reasons) + ".")
        else:
            pieces.append(
                f"Plan: move your {piece_name} from {chess.square_name(move.from_square)} "
                f"to {chess.square_name(move.to_square)}; then check what the new square "
                "attacks and what it leaves undefended."
            )

    explanation = " ".join(pieces)
    played_move = context.get("played_move")
    if played_move and played_move != recommended_move:
        explanation = f"You played {played_move}. {explanation}"

    if recommended_move == engine_best_move:
        explanation += (
            f" ChessMentor recommends {recommended_move}, which is also "
            "Stockfish's strongest move."
        )
    else:
        explanation += (
            f" ChessMentor recommends {recommended_move} as the teaching move; "
            f"Stockfish's strongest move is {engine_best_move}. The two choices "
            "are kept separate so you can compare the practical idea with the engine line."
        )
    return explanation

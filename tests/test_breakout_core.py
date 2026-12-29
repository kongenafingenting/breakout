import unittest

from breakout_core import BreakoutGame


class BreakoutGameTests(unittest.TestCase):
    def test_initial_state(self) -> None:
        game = BreakoutGame()
        self.assertEqual(game.state, "ready")
        self.assertEqual(game.lives, 3)
        self.assertEqual(game.score, 0)
        self.assertEqual(game.level, 1)
        self.assertEqual(game.bricks_remaining, 50)
        self.assertEqual(game.ball_x, game.paddle_x)

    def test_paddle_moves_and_ball_follows_before_launch(self) -> None:
        game = BreakoutGame()
        game.update(0.1, -1)
        self.assertAlmostEqual(game.paddle_x, 348)
        self.assertEqual(game.ball_x, game.paddle_x)

    def test_paddle_stays_inside_the_game_box(self) -> None:
        game = BreakoutGame()
        game.update(2, -1)
        self.assertEqual(game.paddle_x, game.PADDLE_WIDTH / 2)
        game.update(2, 1)
        self.assertEqual(game.paddle_x, game.WIDTH - game.PADDLE_WIDTH / 2)

    def test_launch_starts_the_ball(self) -> None:
        game = BreakoutGame()
        self.assertTrue(game.launch())
        self.assertEqual(game.state, "playing")
        self.assertGreater(game.ball_vx, 0)
        self.assertLess(game.ball_vy, 0)
        self.assertFalse(game.launch())

    def test_side_wall_bounces_ball(self) -> None:
        game = BreakoutGame()
        game.launch()
        game.ball_x = game.BALL_RADIUS + 1
        game.ball_y = 300
        game.ball_vx = -100
        game.ball_vy = 0
        game.update(0.1)
        self.assertGreater(game.ball_vx, 0)
        self.assertGreaterEqual(game.ball_x, game.BALL_RADIUS)

    def test_top_wall_bounces_ball(self) -> None:
        game = BreakoutGame()
        game.launch()
        game.ball_x = 400
        game.ball_y = game.BALL_RADIUS + 1
        game.ball_vx = 0
        game.ball_vy = -100
        game.update(0.1)
        self.assertGreater(game.ball_vy, 0)
        self.assertGreaterEqual(game.ball_y, game.BALL_RADIUS)

    def test_paddle_bounce_sends_ball_upward(self) -> None:
        game = BreakoutGame()
        game.launch()
        game.ball_x = game.paddle_x
        game.ball_y = game.PADDLE_Y - game.BALL_RADIUS - 1
        game.ball_vx = 0
        game.ball_vy = 200
        game.update(0.05)
        self.assertLess(game.ball_vy, 0)
        self.assertLessEqual(game.ball_y, game.PADDLE_Y - game.BALL_RADIUS)

    def test_brick_hit_scores_and_bounces_ball(self) -> None:
        game = BreakoutGame()
        game.launch()
        for index, brick in enumerate(game.bricks):
            if index > 1:
                brick.alive = False
        brick = game.bricks[0]
        game.ball_x = brick.x + brick.width / 2
        game.ball_y = brick.y - game.BALL_RADIUS - 1
        game.ball_vx = 0
        game.ball_vy = 200
        game.update(0.05)
        self.assertFalse(brick.alive)
        self.assertEqual(game.score, 10)
        self.assertEqual(game.bricks_remaining, 1)
        self.assertLess(game.ball_vy, 0)

    def test_lost_ball_costs_a_life_and_resets(self) -> None:
        game = BreakoutGame(lives=2)
        game.launch()
        game.ball_x = 400
        game.ball_y = game.HEIGHT + game.BALL_RADIUS + 1
        game.ball_vx = 0
        game.ball_vy = 100
        game.update(0.01)
        self.assertEqual(game.lives, 1)
        self.assertEqual(game.state, "ready")
        self.assertEqual(game.ball_vy, 0)

    def test_last_life_ends_the_game(self) -> None:
        game = BreakoutGame(lives=1)
        game.launch()
        game.ball_x = 400
        game.ball_y = game.HEIGHT + game.BALL_RADIUS + 1
        game.ball_vx = 0
        game.ball_vy = 100
        game.update(0.01)
        self.assertEqual(game.lives, 0)
        self.assertEqual(game.state, "game_over")

    def test_pause_stops_movement_and_resumes(self) -> None:
        game = BreakoutGame()
        game.launch()
        ball_x = game.ball_x
        self.assertTrue(game.toggle_pause())
        game.update(1, 1)
        self.assertEqual(game.ball_x, ball_x)
        self.assertEqual(game.paddle_x, game.WIDTH / 2)
        self.assertTrue(game.toggle_pause())
        self.assertEqual(game.state, "playing")

    def test_clearing_bricks_advances_to_next_level(self) -> None:
        game = BreakoutGame()
        for brick in game.bricks:
            brick.alive = False
        game.state = "playing"
        game.ball_x = 400
        game.ball_y = 300
        game.ball_vx = 100
        game.ball_vy = 100
        game.update(0.01)
        self.assertEqual(game.state, "level_complete")
        self.assertTrue(game.launch())
        self.assertEqual(game.level, 2)
        self.assertEqual(game.state, "playing")
        self.assertEqual(game.bricks_remaining, 50)

    def test_restart_resets_the_game(self) -> None:
        game = BreakoutGame()
        game.score = 100
        game.lives = 1
        game.level = 4
        game.state = "game_over"
        game.restart()
        self.assertEqual(game.score, 0)
        self.assertEqual(game.lives, 3)
        self.assertEqual(game.level, 1)
        self.assertEqual(game.state, "ready")
        self.assertEqual(game.bricks_remaining, 50)


if __name__ == "__main__":
    unittest.main()

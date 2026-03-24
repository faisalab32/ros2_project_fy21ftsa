



import threading
import sys, time
import cv2
import numpy as np
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist, Vector3
from sensor_msgs.msg import Image
from cv_bridge import CvBridge, CvBridgeError
from rclpy.exceptions import ROSInterruptException
import signal



class colourIdentifier(Node):
    def __init__(self):
        super().__init__('cI')

        # Initialise the value you wish to use for sensitivity in the colour detection (10 should be enough)
        # Remember to initialise a CvBridge() and set up a subscriber to the image topic you wish to use
        # We covered which topic to subscribe to should you wish to receive image data
        self.bridge = CvBridge()
        self.subscription = self.create_subscription(Image, '/camera/image_raw', self.callback, 10)
        self.sensitivity = 10
        self.subscription  # prevent unused variable warning

    def callback(self, data):
        try:
        # Convert the received image into a opencv image
            cv_image = self.bridge.imgmsg_to_cv2(data, "bgr8")
        # Set the upper and lower bounds for the two colours you wish to identify
            hsv_green_lower = np.array([60 - self.sensitivity, 100, 100])
            hsv_green_upper = np.array([60 + self.sensitivity, 255, 255])

        # Convert the rgb image into a hsv image
            hsv_image = cv2.cvtColor(cv_image, cv2.COLOR_BGR2HSV)

        # Filter out everything but particular colours using the cv2.inRange() method
        # Do this for each colour
        


        # To combine the masks you should use the cv2.bitwise_or() method
        # You can only bitwise_or two images at once, so multiple calls are necessary for more than two colours


        # Apply the mask to the original image using the cv2.bitwise_and() method
        # As mentioned on the worksheet the best way to do this is to...
        #bitwise and an image with itself and pass the mask to the mask parameter (rgb_image,rgb_image, mask=mask)
        # As opposed to performing a bitwise_and on the mask and the image.
            lower_red1 = np.array([0, 100, 100])
            upper_red1 = np.array([self.sensitivity, 255, 255])

            # Upper red range
            lower_red2 = np.array([179 - self.sensitivity, 100, 100])
            upper_red2 = np.array([179, 255, 255])

            lower_green = np.array([60 - self.sensitivity, 100, 100])
            upper_green = np.array([60 + self.sensitivity, 255, 255])
            
            lower_blue = np.array([120 - self.sensitivity, 100, 100])
            upper_blue = np.array([120 + self.sensitivity, 255, 255])
            
            red_mask1 = cv2.inRange(hsv_image, lower_red1, upper_red1)
            red_mask2 = cv2.inRange(hsv_image, lower_red2, upper_red2)
            red_mask = cv2.bitwise_or(red_mask1, red_mask2)

            green_mask = cv2.inRange(hsv_image, lower_green, upper_green)
            
            contours, _ = cv2.findContours(green_mask, mode=cv2.RETR_TREE, method=cv2.CHAIN_APPROX_SIMPLE)
            
            
            if len(contours) > 0:
                c = max(contours, key=cv2.contourArea)
                area = cv2.contourArea(c)
                print("Green area:", area)
            else:
                print("No green detected")
            
            
            blue_mask = cv2.inRange(hsv_image, lower_blue, upper_blue)

            rg_mask = cv2.bitwise_or(red_mask, green_mask)
            combined_mask = cv2.bitwise_or(rg_mask, blue_mask)
           


        #Show the resultant images you have created. You can show all of them or just the end result if you wish to.
            # Display image
            cv2.namedWindow('camera_Feed',cv2.WINDOW_NORMAL) 
            cv2.imshow('camera_Feed', combined_mask)
            cv2.resizeWindow('camera_Feed', 320, 240) 
            cv2.waitKey(3)

        except CvBridgeError as e:
            self.get_logger().error(f"CvBridge Error: {e}")
# Create a node of your class in the main and ensure it stays up and running
# handling exceptions and such
def main():
    def signal_handler(sig, frame):
        rclpy.shutdown()

    
    # Instantiate your class
    # And rclpy.init the entire node
    rclpy.init(args=None)
    cI = colourIdentifier()

    signal.signal(signal.SIGINT, signal_handler)
    thread = threading.Thread(target=rclpy.spin, args=(cI,), daemon=True)
    thread.start()

    try:
        while rclpy.ok():
            continue
    except ROSInterruptException:
        pass
    # Remember to destroy all image windows before closing node
    cv2.destroyAllWindows()
    
# Check if the node is executing in the main path
if __name__ == '__main__':
    main()

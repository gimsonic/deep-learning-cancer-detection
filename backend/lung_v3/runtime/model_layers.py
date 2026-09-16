"""Exact V3 graph structure in TensorFlow; learned arrays are transferred, never trained."""
import os
os.environ.setdefault('KERAS_BACKEND','tensorflow')
os.environ.setdefault('TF_ENABLE_ONEDNN_OPTS','0')
os.environ.setdefault('TF_CPP_MIN_LOG_LEVEL','2')
import numpy as np
import tensorflow as tf
import keras
tf.config.experimental.enable_tensor_float_32_execution(False)
tf.config.experimental.enable_op_determinism()
tf.config.threading.set_intra_op_parallelism_threads(4)
tf.config.threading.set_inter_op_parallelism_threads(1)
keras.mixed_precision.set_global_policy('float32')

@keras.saving.register_keras_serializable(package='FrozenV3')
class GrayInput(keras.layers.Layer):
    def __init__(self,center=False,**kwargs):
        super().__init__(**kwargs);self.center=center
    def build(self,shape):
        self.mean=self.add_weight(name='mean',shape=(3,),initializer='zeros',trainable=False)
        self.std=self.add_weight(name='std',shape=(3,),initializer='ones',trainable=False)
    def call(self,x):
        if self.center:x=x[:,1:2,:,:]
        x=tf.transpose(x,[0,2,3,1])
        if self.center:x=tf.raw_ops.ResizeBilinear(images=x,size=[96,96],align_corners=False,half_pixel_centers=True)
        return (tf.repeat(x,3,axis=-1)-self.mean)/self.std
    def get_config(self):return {**super().get_config(),'center':self.center}

@keras.saving.register_keras_serializable(package='FrozenV3')
class FrozenBatchNorm(keras.layers.Layer):
    def __init__(self,epsilon=1e-5,**kwargs):super().__init__(**kwargs);self.epsilon=epsilon
    def build(self,shape):
        n=int(shape[-1])
        self.gamma=self.add_weight(name='gamma',shape=(n,),initializer='ones',trainable=False)
        self.beta=self.add_weight(name='beta',shape=(n,),initializer='zeros',trainable=False)
        self.mean=self.add_weight(name='running_mean',shape=(n,),initializer='zeros',trainable=False)
        self.variance=self.add_weight(name='running_var',shape=(n,),initializer='ones',trainable=False)
    def call(self,x):return tf.nn.batch_normalization(x,self.mean,self.variance,self.beta,self.gamma,self.epsilon)
    def get_config(self):return {**super().get_config(),'epsilon':self.epsilon}

@keras.saving.register_keras_serializable(package='FrozenV3')
class TorchMaxPool(keras.layers.Layer):
    def call(self,x):
        return tf.nn.max_pool2d(tf.pad(x,[[0,0],[1,1],[1,1],[0,0]],constant_values=float('-inf')),ksize=3,strides=2,padding='VALID')

@keras.saving.register_keras_serializable(package='FrozenV3')
class ResizeLike(keras.layers.Layer):
    def call(self,inputs):
        x,reference=inputs
        return tf.raw_ops.ResizeBilinear(images=x,size=tf.shape(reference)[1:3],align_corners=False,half_pixel_centers=True)
    def compute_output_shape(self,shapes):return (shapes[0][0],shapes[1][1],shapes[1][2],shapes[0][-1])

@keras.saving.register_keras_serializable(package='FrozenV3')
class SqueezeLogit(keras.layers.Layer):
    def call(self,x):return tf.squeeze(x,axis=-1)
